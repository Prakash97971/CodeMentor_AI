# app.py
from __future__ import annotations

import json
from typing import Any, Dict

import streamlit as st

from engine import analyze_submission


st.set_page_config(
    page_title="CodeMentor AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


def render_similarity_card(item: Dict[str, Any], idx: int) -> None:
    title = item.get("title", "Unknown Problem")
    score = float(item.get("score", 0.0))
    editorial = item.get("editorial", "")
    problem_id = item.get("problem_id", "unknown")

    with st.container(border=True):
        st.markdown(f"**{idx}. {title}**")
        st.caption(f"Problem ID: {problem_id} | Similarity: {score:.4f}")
        st.write(editorial[:700] + ("..." if len(editorial) > 700 else ""))


def render_structural_metrics(features: Dict[str, Any]) -> None:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Parser", features.get("parser_used", "unknown"))
    c2.metric("Loop Count", features.get("loop_count", 0))
    c3.metric("Max Loop Depth", features.get("max_loop_depth", 0))
    c4.metric("Estimated Complexity", features.get("estimated_complexity", "Unknown"))

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Functions", features.get("function_count", 0))
    c6.metric("Branches", features.get("branch_count", 0))
    c7.metric("Recursion", "Yes" if features.get("recursion_hint") else "No")
    c8.metric("Nested Loops", "Yes" if features.get("nested_loop_hint") else "No")


def main() -> None:
    st.title("CodeMentor AI")
    st.caption("Paste a problem statement and your code. The app will analyze the solution and explain the result.")

    with st.sidebar:
        st.header("How to use")
        st.write("1. Paste the problem statement.")
        st.write("2. Paste your code.")
        st.write("3. Click Analyze Submission.")

    col1, col2 = st.columns([1.05, 1.4], gap="large")

    with col1:
        st.subheader("Problem Statement")
        question = st.text_area(
            "Problem statement",
            height=260,
            placeholder="Paste the competitive programming problem here...",
            label_visibility="collapsed",
        )

        st.subheader("Your Code")
        code = st.text_area(
            "Code",
            height=430,
            placeholder="Paste your solution here...",
            label_visibility="collapsed",
        )

        analyze_clicked = st.button(
            "Analyze Submission",
            type="primary",
            use_container_width=True,
        )

    with col2:
        st.subheader("Results")

        if analyze_clicked:
            if not question.strip():
                st.error("Please paste a problem statement.")
                st.stop()

            if not code.strip():
                st.error("Please paste your code.")
                st.stop()

            with st.spinner("Analyzing code..."):
                result = analyze_submission(code=code, question=question)

            verdict_pred = result.get("verdict_prediction", result.get("model_prediction", {}))
            algorithm_pred = result.get("algorithm_prediction", {})
            coach_decision = result.get("coach_decision", {})
            structural_features = result.get("structural_features", {})
            similar_solutions = result.get("similar_solutions", [])
            llm_explanation = result.get("llm_explanation", "")

            top_left, top_mid, top_right = st.columns(3)

            with top_left:
                st.metric(
                    "Verdict",
                    verdict_pred.get("predicted_label", "N/A"),
                    f"{verdict_pred.get('confidence_pct', 0.0)}%",
                )

            with top_mid:
                algo_labels = algorithm_pred.get("predicted_labels", [])
                st.metric(
                    "Algorithms",
                    ", ".join(algo_labels[:2]) if algo_labels else "N/A",
                    f"{algorithm_pred.get('confidence_pct', 0.0)}%",
                )

            with top_right:
                st.metric(
                    "Coach Verdict",
                    coach_decision.get("status", "N/A"),
                    f"Risk {coach_decision.get('risk_score', 0.0):.3f}",
                )

            st.markdown("### Structural Features")
            render_structural_metrics(structural_features)

            st.markdown("### Verdict Ranking")
            verdict_ranking = verdict_pred.get("ranking", [])
            if verdict_ranking:
                for item in verdict_ranking:
                    st.write(f"- **{item['label']}**: {item['probability']:.4f}")
            else:
                st.write("No verdict ranking available.")

            st.markdown("### Algorithm Ranking")
            algo_ranking = algorithm_pred.get("ranking", [])
            if algo_ranking:
                for item in algo_ranking:
                    st.write(f"- **{item['label']}**: {item['probability']:.4f}")
            else:
                st.write("No algorithm ranking available.")

            st.markdown("### Coach Reasons")
            reasons = coach_decision.get("reasons", [])
            if reasons:
                for reason in reasons:
                    st.write(f"- {reason}")
            else:
                st.write("No strong risk factors detected.")

            st.markdown("### Explanation")
            st.markdown(llm_explanation if llm_explanation else "No explanation returned.")

            st.markdown("### Similar Accepted Solutions")
            if similar_solutions:
                for i, item in enumerate(similar_solutions, start=1):
                    render_similarity_card(item, i)
            else:
                st.info("No similar solutions found.")

            with st.expander("Raw Output"):
                st.json(result)

            st.download_button(
                label="Download Analysis JSON",
                data=json.dumps(result, indent=2, ensure_ascii=False),
                file_name="codementor_analysis.json",
                mime="application/json",
                use_container_width=True,
            )

        else:
            st.info("Paste a problem and code, then click Analyze Submission.")

            with st.expander("What this app does"):
                st.write("It combines structural analysis, verdict prediction, algorithm prediction, retrieval, and one explanation.")
                st.write("The user only needs to provide the problem statement and code.")

if __name__ == "__main__":
    main()