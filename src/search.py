"""Validated local index loading and text-query ranking.

Run from the project root: python -m src.search "a golden retriever"
"""

import argparse
import json
from pathlib import Path

import numpy as np

from src.encoder import ROOT, load_model


def normalize(vectors):
    vectors = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    if not np.all(np.isfinite(vectors)) or np.any(norms <= 0):
        raise ValueError("Embeddings must be finite and nonzero.")
    return vectors / norms


def rank(embeddings, query_vector, top_k=5):
    if top_k < 1:
        raise ValueError("Result count must be positive.")
    images = normalize(embeddings)
    query = normalize(query_vector)
    if images.ndim != 2 or query.shape != (images.shape[1],):
        raise ValueError("Image and query embedding dimensions do not match.")
    scores = images @ query
    order = np.argsort(-scores, kind="stable")[:top_k]
    return [(int(i), float(scores[i])) for i in order]


def load_index(index_dir):
    index_dir = Path(index_dir)
    try:
        manifest = json.loads((index_dir / "index_manifest.json").read_text(encoding="utf-8"))
        embeddings = np.load(index_dir / manifest["embeddings_file"], allow_pickle=False)
    except FileNotFoundError as error:
        raise ValueError("Index missing. Run python -m src.indexer first.") from error
    if manifest.get("format_version") != 1:
        raise ValueError("Unsupported index format; rebuild the index.")
    if embeddings.ndim != 2 or embeddings.shape[0] != len(manifest["images"]) or not len(embeddings):
        raise ValueError("Index rows do not match image metadata; rebuild the index.")
    normalize(embeddings)
    for image in manifest["images"]:
        path = (ROOT / image["path"]).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Image missing or outside project: {image['path']}. Rebuild the index.")
    return manifest, embeddings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--index-dir", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--offline", action="store_true", help="Use only cached model files")
    args = parser.parse_args()
    try:
        if not args.query.strip():
            raise ValueError("Enter a nonempty query.")
        if args.top_k < 1:
            raise ValueError("Result count must be positive.")
        manifest, embeddings = load_index(args.index_dir)
        model = load_model(manifest["model_id"], args.device, args.offline)
        vector = model.encode([args.query.strip()], convert_to_numpy=True)[0]
        results = [dict(manifest["images"][i], score=score) for i, score in rank(embeddings, vector, args.top_k)]
        print(json.dumps(results, indent=2, ensure_ascii=True))
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Search failed: {error}\n")


if __name__ == "__main__":
    main()

