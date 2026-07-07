# engine.py
from __future__ import annotations
import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn.functional as F

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover
    def load_dotenv(*args, **kwargs):
        return None

try:
    from groq import Groq
except Exception:  # pragma: no cover
    Groq = None  # type: ignore

from transformers import AutoModelForSequenceClassification, AutoTokenizer

from structural import extract_structural_features
from vector_db import retrieve_similar

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


def _resolve_model_dir(env_name: str, *relative_candidates: str) -> Path:
    env_value = os.getenv(env_name)
    if env_value:
        p = Path(env_value).expanduser().resolve()
        if p.exists():
            return p

    for rel in relative_candidates:
        p = (BASE_DIR / rel).resolve()
        if p.exists():
            return p

    return (BASE_DIR / relative_candidates[0]).resolve()


VERDICT_MODEL_DIR = _resolve_model_dir(
    "VERDICT_MODEL_DIR",
    "model/verdict_model",
    "models/verdict_model",
    "verdict_model",
    "ibm_codenet_finetuned",
)

ALGORITHM_MODEL_DIR = _resolve_model_dir(
    "ALGORITHM_MODEL_DIR",
    "model/algorithm_model",
    "models/algorithm_model",
    "algorithm_model",
    "algorithm_classifier_model",
)

GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama-3.3-70b-versatile")
MAX_LENGTH = int(os.getenv("CODEMENTOR_MAX_LENGTH", "512"))
ALGORITHM_THRESHOLD = float(os.getenv("ALGORITHM_THRESHOLD", "0.5"))


def _get_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


DEVICE = _get_device()


def _truncate(text: str, limit: int = 500) -> str:
    text = text or ""
    return text if len(text) <= limit else text[:limit].rstrip() + "..."


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _detect_language(code: str) -> str:
    text = (code or "").lower()

    if "#include" in text or "std::" in text or "cout<<" in text or "cin>>" in text:
        return "cpp"
    if "public static void main" in text or "system.out.println" in text or "import java" in text:
        return "java"
    if "console.log" in text or "function(" in text or "=>" in text or "let " in text or "const " in text:
        return "javascript"
    if re.search(r"^\s*def\s+\w+\s*\(", code, flags=re.M) or "print(" in text or "import " in text:
        return "python"
    if "scanf(" in text or "printf(" in text:
        return "c"

    return "unknown"


def _normalize_language(language: Optional[str], code: str) -> str:
    lang = (language or "").strip().lower()
    if lang:
        if "cpp" in lang or "c++" in lang or "gnu c++" in lang:
            return "cpp"
        if "python" in lang:
            return "python"
        if "java" in lang:
            return "java"
        if "javascript" in lang or lang == "js":
            return "javascript"
        if lang == "c" or "gnu c" in lang:
            return "c"
    return _detect_language(code)


@lru_cache(maxsize=1)
def _get_tokenizer() -> AutoTokenizer:
    for model_dir in (VERDICT_MODEL_DIR, ALGORITHM_MODEL_DIR):
        try:
            return AutoTokenizer.from_pretrained(str(model_dir), use_fast=False)
        except Exception:
            continue
    raise FileNotFoundError(
        "Could not load tokenizer from verdict or algorithm model folders."
    )


def _label_names_from_model(
    model: Any,
    model_dir: Path,
    fallback_two: Optional[List[str]] = None,
) -> List[str]:
    label_map = _read_json(model_dir / "label_map.json")

    if label_map:
        kept_tags = label_map.get("kept_tags")
        if isinstance(kept_tags, list) and kept_tags:
            return [str(x) for x in kept_tags]

        id2label = label_map.get("id2label")
        if isinstance(id2label, dict) and id2label:
            n = int(getattr(model.config, "num_labels", len(id2label)) or len(id2label))
            labels = []
            for i in range(n):
                label = id2label.get(str(i), id2label.get(i))
                labels.append(str(label) if label is not None else f"LABEL_{i}")
            if fallback_two and all(str(x).startswith("LABEL_") for x in labels):
                return fallback_two
            return labels

    id2label = getattr(model.config, "id2label", {}) or {}
    n = int(getattr(model.config, "num_labels", 0) or len(id2label) or 0)
    labels = []
    for i in range(n):
        label = id2label.get(i, id2label.get(str(i)))
        labels.append(str(label) if label is not None else f"LABEL_{i}")

    if fallback_two and (not labels or all(str(x).startswith("LABEL_") for x in labels)):
        return fallback_two

    return labels or (fallback_two[:] if fallback_two else [])


def _load_threshold(model_dir: Path, default: float) -> float:
    label_map = _read_json(model_dir / "label_map.json")
    if "best_threshold" in label_map:
        try:
            return float(label_map["best_threshold"])
        except Exception:
            pass
    if "threshold" in label_map:
        try:
            return float(label_map["threshold"])
        except Exception:
            pass

    metrics = _read_json(model_dir / "metrics.json")
    if "best_threshold" in metrics:
        try:
            return float(metrics["best_threshold"])
        except Exception:
            pass

    return default


@lru_cache(maxsize=1)
def _get_verdict_bundle() -> Dict[str, Any]:
    kwargs: Dict[str, Any] = {}
    if DEVICE.type == "cuda":
        kwargs["torch_dtype"] = torch.float16

    model = AutoModelForSequenceClassification.from_pretrained(str(VERDICT_MODEL_DIR), **kwargs)
    model.to(DEVICE)
    model.eval()

    labels = _label_names_from_model(model, VERDICT_MODEL_DIR, fallback_two=["AC", "TLE"])
    return {"model": model, "labels": labels}


@lru_cache(maxsize=1)
def _get_algorithm_bundle() -> Dict[str, Any]:
    kwargs: Dict[str, Any] = {}
    if DEVICE.type == "cuda":
        kwargs["torch_dtype"] = torch.float16

    model = AutoModelForSequenceClassification.from_pretrained(str(ALGORITHM_MODEL_DIR), **kwargs)
    model.to(DEVICE)
    model.eval()

    labels = _label_names_from_model(model, ALGORITHM_MODEL_DIR, fallback_two=None)
    threshold = _load_threshold(ALGORITHM_MODEL_DIR, ALGORITHM_THRESHOLD)

    return {"model": model, "labels": labels, "threshold": threshold}


def _predict_verdict(code: str, max_length: int = MAX_LENGTH) -> Dict[str, Any]:
    bundle = _get_verdict_bundle()
    tokenizer = _get_tokenizer()
    model = bundle["model"]
    labels = bundle["labels"]

    inputs = tokenizer(
        code,
        return_tensors="pt",
        truncation=True,
        max_length=max_length,
        padding=False,
    ).to(DEVICE)

    with torch.inference_mode():
        outputs = model(**inputs)
        probs = F.softmax(outputs.logits, dim=-1)[0]

    top_prob, top_idx = torch.max(probs, dim=0)
    topk = torch.topk(probs, k=min(3, len(probs)))

    ranking = [
        {
            "label": labels[idx],
            "probability": float(probs[idx].item()),
        }
        for idx in topk.indices.tolist()
    ]

    return {
        "predicted_label": labels[top_idx.item()],
        "confidence": float(top_prob.item()),
        "confidence_pct": round(float(top_prob.item()) * 100, 1),
        "ranking": ranking,
    }


def _predict_algorithm(code: str, max_length: int = MAX_LENGTH) -> Dict[str, Any]:
    bundle = _get_algorithm_bundle()
    tokenizer = _get_tokenizer()
    model = bundle["model"]
    labels = bundle["labels"]
    threshold = float(bundle["threshold"])

    inputs = tokenizer(
        code,
        return_tensors="pt",
        truncation=True,
        max_length=max_length,
        padding=False,
    ).to(DEVICE)

    with torch.inference_mode():
        outputs = model(**inputs)
        probs = torch.sigmoid(outputs.logits)[0]

    scored = sorted(
        [(float(probs[i].item()), labels[i]) for i in range(len(labels))],
        key=lambda x: x[0],
        reverse=True,
    )

    ranking = [
        {
            "label": label,
            "probability": prob,
        }
        for prob, label in scored[:5]
    ]

    predicted = [label for prob, label in scored if prob >= threshold]
    if not predicted:
        predicted = [label for _, label in scored[:3]]

    top_prob = scored[0][0] if scored else 0.0

    return {
        "predicted_labels": predicted,
        "threshold": threshold,
        "confidence": top_prob,
        "confidence_pct": round(top_prob * 100, 1),
        "ranking": ranking,
    }


def _build_feature_summary(features: Dict[str, Any]) -> Dict[str, Any]:
    symbolic = features.get("symbolic_complexity", {}) or {}
    return {
        "estimated_complexity": symbolic.get("overall", "Unknown"),
        "function_count": features.get("function_count", 0),
        "loop_count": features.get("loop_count", 0),
        "max_loop_depth": features.get("max_loop_depth", 0),
        "branch_count": features.get("branch_count", 0),
        "recursion_hint": features.get("recursion_hint", False),
        "nested_loop_hint": features.get("nested_loop_hint", False),
        "suspicious_lines": features.get("suspicious_lines", []),
        "loop_hierarchy": (features.get("loop_hierarchy", []) or [])[:12],
    }


def _build_prediction_summary(verdict_pred: Dict[str, Any], algorithm_pred: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "verdict": verdict_pred.get("predicted_label", "Unknown"),
        "verdict_confidence": f"{verdict_pred.get('confidence_pct', 0)}%",
        "algorithms": algorithm_pred.get("predicted_labels", []),
        "algorithm_confidence": f"{algorithm_pred.get('confidence_pct', 0)}%",
        "algorithm_threshold": algorithm_pred.get("threshold", ALGORITHM_THRESHOLD),
        "algorithm_ranking": algorithm_pred.get("ranking", []),
    }


def _build_retrieval_query(
    question: str,
    code: str,
    language: str,
    structural_features: Dict[str, Any],
    verdict_pred: Dict[str, Any],
    algorithm_pred: Dict[str, Any],
) -> str:
    algos = algorithm_pred.get("predicted_labels", [])
    symbolic = structural_features.get("symbolic_complexity", {}) or {}

    parts = [
        f"Language: {language}",
        f"Problem: {_truncate(question, 800)}",
        f"Verdict: {verdict_pred.get('predicted_label', 'Unknown')}",
        f"Algorithms: {', '.join(algos[:3]) if algos else 'None'}",
        f"Estimated complexity: {symbolic.get('overall', 'Unknown')}",
        f"Loop count: {structural_features.get('loop_count', 0)}",
        f"Max loop depth: {structural_features.get('max_loop_depth', 0)}",
        f"Recursion hint: {structural_features.get('recursion_hint', False)}",
        f"Code snippet: {_truncate(code, 600)}",
    ]
    return "\n".join(parts)


def _risk_from_signals(verdict_pred: Dict[str, Any], features: Dict[str, Any]) -> Dict[str, Any]:
    predicted_label = verdict_pred.get("predicted_label", "UNKNOWN")
    confidence = float(verdict_pred.get("confidence", 0.0))

    symbolic = features.get("symbolic_complexity", {}) or {}
    estimated_complexity = symbolic.get("overall", "Unknown")

    risk_score = 0.0
    reasons: List[str] = []

    if predicted_label in {"TLE", "WA", "RE", "MLE"}:
        risk_score += 0.45
        reasons.append(f"Model leans toward {predicted_label}.")
    elif predicted_label == "AC":
        risk_score += 0.10
        reasons.append("Model leans toward AC.")

    if estimated_complexity in {"O(N^2)", "O(N^2 log N)", "O(N^3)"}:
        risk_score += 0.30
        reasons.append(f"Estimated complexity is {estimated_complexity}.")
    elif estimated_complexity == "O(?)":
        risk_score += 0.08
        reasons.append("Structural complexity is uncertain.")

    if features.get("max_loop_depth", 0) >= 2:
        risk_score += 0.20
        reasons.append("Nested loops detected.")
    if features.get("recursion_hint", False):
        risk_score += 0.10
        reasons.append("Recursion detected.")

    if confidence < 0.60:
        risk_score += 0.10
        reasons.append("Model confidence is moderate/low.")

    risk_score = min(1.0, risk_score)

    if risk_score >= 0.70:
        status = "High Risk"
    elif risk_score >= 0.40:
        status = "Review Needed"
    else:
        status = "Likely OK"

    return {
        "status": status,
        "risk_score": round(risk_score, 3),
        "reasons": reasons[:6],
    }


def _fallback_explanation(
    code: str,
    question: str,
    language: str,
    verdict_pred: Dict[str, Any],
    algorithm_pred: Dict[str, Any],
    features: Dict[str, Any],
    coach_decision: Dict[str, Any],
    similar_solutions: List[Dict[str, Any]],
) -> str:
    algos = algorithm_pred.get("predicted_labels", [])
    symbolic = features.get("symbolic_complexity", {}) or {}
    suspicious_lines = features.get("suspicious_lines", [])

    similar_text = "None"
    if similar_solutions:
        top = similar_solutions[0]
        similar_text = f"{top.get('title', 'Unknown')} (score={top.get('score', 0.0):.3f})"

    return f"""### Summary of the approach

The code appears to use {", ".join(algos) if algos else "an unclear algorithmic pattern"}.
The verdict model leans toward {verdict_pred.get("predicted_label", "Unknown")}.
The structural scan suggests {symbolic.get("overall", "unknown")}.

### Betterments

- Simplify the control flow where possible.
- Reduce any nested-loop or recursion depth if it is not required.
- Avoid expensive operations inside loops.
- Keep container copies and repeated work minimal.

### Coach verdict

{coach_decision.get("status", "Review Needed")} with risk score {coach_decision.get("risk_score", 0.0):.3f}.
Reasons: {", ".join(coach_decision.get("reasons", [])) if coach_decision.get("reasons") else "No strong risk signals."}

### Vulnerable Part

{("Suspicious lines: " + ", ".join(map(str, suspicious_lines))) if suspicious_lines else "None"}

Similar accepted solution: {similar_text}
"""


def _ask_llm(
    code: str,
    question: str,
    language: str,
    verdict_pred: Dict[str, Any],
    algorithm_pred: Dict[str, Any],
    features: Dict[str, Any],
    similar_solutions: List[Dict[str, Any]],
    coach_decision: Dict[str, Any],
) -> str:
    if Groq is None:
        return _fallback_explanation(
            code=code,
            question=question,
            language=language,
            verdict_pred=verdict_pred,
            algorithm_pred=algorithm_pred,
            features=features,
            coach_decision=coach_decision,
            similar_solutions=similar_solutions,
        )

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return _fallback_explanation(
            code=code,
            question=question,
            language=language,
            verdict_pred=verdict_pred,
            algorithm_pred=algorithm_pred,
            features=features,
            coach_decision=coach_decision,
            similar_solutions=similar_solutions,
        )

    client = Groq(api_key=api_key)

    feature_summary = _build_feature_summary(features)
    prediction_summary = _build_prediction_summary(verdict_pred, algorithm_pred)

    similar_block = []
    for item in similar_solutions[:3]:
        similar_block.append(
            f"- {item.get('title', 'Unknown')} | score={item.get('score', 0.0):.3f}"
            f"\n  editorial: {_truncate(item.get('editorial', ''), 250)}"
        )

    prompt = f"""
You are an expert competitive programming coach.

Use only the provided evidence.
Do not claim certainty about hidden tests.
Do not mention internal tooling.

[PROBLEM]
{question}

[LANGUAGE]
{language}

[USER CODE]
{_truncate(code, 2500)}

[VERDICT MODEL]
{prediction_summary["verdict"]} ({prediction_summary["verdict_confidence"]})

[ALGORITHM MODEL]
{", ".join(prediction_summary["algorithms"]) if prediction_summary["algorithms"] else "None"}
Confidence: {prediction_summary["algorithm_confidence"]}
Threshold: {prediction_summary["algorithm_threshold"]}

[STRUCTURAL FEATURES]
{feature_summary}

[SIMILAR ACCEPTED SOLUTIONS]
{chr(10).join(similar_block) if similar_block else "None"}

[COACH DECISION]
{coach_decision}

Write exactly these headings:

### Summary of the approach
Explain what algorithm the code appears to implement.

### Betterments
Give 3-5 practical improvements.

### Coach verdict
Explain the coach decision and mention the confidence level.

### Vulnerable Part
Point out the most suspicious line(s) or write "None".
""".strip()

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=1200,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return _fallback_explanation(
            code=code,
            question=question,
            language=language,
            verdict_pred=verdict_pred,
            algorithm_pred=algorithm_pred,
            features=features,
            coach_decision=coach_decision,
            similar_solutions=similar_solutions,
        )


def analyze_submission(code: str, question: str, language: Optional[str] = None) -> Dict[str, Any]:
    code = code or ""
    question = question or ""
    detected_language = _normalize_language(language, code)

    structural_features = extract_structural_features(code, detected_language)
    verdict_prediction = _predict_verdict(code)
    algorithm_prediction = _predict_algorithm(code)

    retrieval_query = _build_retrieval_query(
        question=question,
        code=code,
        language=detected_language,
        structural_features=structural_features,
        verdict_pred=verdict_prediction,
        algorithm_pred=algorithm_prediction,
    )

    try:
        similar_solutions = retrieve_similar(retrieval_query, top_k=3)
    except Exception:
        similar_solutions = []

    coach_decision = _risk_from_signals(verdict_prediction, structural_features)

    llm_explanation = _ask_llm(
        code=code,
        question=question,
        language=detected_language,
        verdict_pred=verdict_prediction,
        algorithm_pred=algorithm_prediction,
        features=structural_features,
        similar_solutions=similar_solutions,
        coach_decision=coach_decision,
    )

    return {
        "language": detected_language,
        "model_prediction": verdict_prediction,   # backward-compatible alias
        "verdict_prediction": verdict_prediction,
        "algorithm_prediction": algorithm_prediction,
        "structural_features": structural_features,
        "coach_decision": coach_decision,
        "similar_solutions": similar_solutions,
        "llm_explanation": llm_explanation,
    }


if __name__ == "__main__":
    sample_code = """
    int main() {
        int n; cin >> n;
        vector<int> a(n);
        sort(a.begin(), a.end());
        for (int i = 0; i < n; i++) cout << a[i] << ' ';
        return 0;
    }
    """
    sample_question = "Given an array, sort it and print the result."
    result = analyze_submission(sample_code, sample_question)
    print(json.dumps(result, indent=2, ensure_ascii=False))