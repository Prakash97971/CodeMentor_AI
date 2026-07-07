# model_loader.py
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Tuple

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

BASE_DIR = Path(__file__).resolve().parent
MODEL_ROOT = Path(os.getenv("MODEL_ROOT", BASE_DIR / "model"))


def _pick_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


DEVICE = _pick_device()


def _resolve_model_dir(env_name: str, *fallbacks: str) -> Path:
    env_value = os.getenv(env_name)
    if env_value:
        path = Path(env_value).expanduser().resolve()
        if path.exists():
            return path

    for rel in fallbacks:
        path = (MODEL_ROOT / rel).resolve()
        if path.exists():
            return path

    return (MODEL_ROOT / fallbacks[0]).resolve()


VERDICT_MODEL_DIR = _resolve_model_dir(
    "VERDICT_MODEL_DIR",
    "verdict_model",
    "ibm_codenet_finetuned",
)

ALGORITHM_MODEL_DIR = _resolve_model_dir(
    "ALGORITHM_MODEL_DIR",
    "algorithm_model",
    "algorithm_classifier_model",
)


@lru_cache(maxsize=1)
def _load_bundle(model_dir: str) -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    path = Path(model_dir)
    if not path.exists():
        raise FileNotFoundError(f"Model directory not found: {path}")

    tokenizer = AutoTokenizer.from_pretrained(
        str(path),
        local_files_only=True,
        use_fast=False,
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        str(path),
        local_files_only=True,
    )
    model.to(DEVICE)
    model.eval()
    return tokenizer, model


@lru_cache(maxsize=1)
def load_verdict_model_bundle() -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    return _load_bundle(str(VERDICT_MODEL_DIR))


@lru_cache(maxsize=1)
def load_algorithm_model_bundle() -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    return _load_bundle(str(ALGORITHM_MODEL_DIR))


# Backward-compatible defaults: verdict model
tokenizer, model = load_verdict_model_bundle()


def get_model():
    return model


def get_tokenizer():
    return tokenizer


def get_device():
    return DEVICE


def get_model_bundle() -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    return load_verdict_model_bundle()


def get_verdict_model_bundle() -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    return load_verdict_model_bundle()


def get_algorithm_model_bundle() -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    return load_algorithm_model_bundle()


def get_verdict_model():
    return load_verdict_model_bundle()[1]


def get_algorithm_model():
    return load_algorithm_model_bundle()[1]