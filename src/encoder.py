"""Shared CLIP encoder and project-local model cache."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "sentence-transformers/clip-ViT-B-32"


def load_model(model_id=MODEL_ID, device="cpu", offline=False):
    os.environ.setdefault("HF_HOME", str(ROOT / ".cache" / "huggingface"))
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        model_id,
        device=device,
        cache_folder=str(ROOT / ".cache" / "models"),
        local_files_only=offline,
    )

