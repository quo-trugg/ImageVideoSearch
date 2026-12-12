"""Build a CLIP index: python -m src.indexer"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src.encoder import MODEL_ID, ROOT, load_model
from src.search import normalize


def build_index(metadata_path, index_dir, batch_size=8, device="cpu", offline=False):
    if batch_size < 1:
        raise ValueError("Batch size must be positive.")
    records = json.loads(Path(metadata_path).read_text(encoding="utf-8"))["images"]
    valid = []
    hashes = set()
    for record in records:
        path = (ROOT / record["path"]).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError(f"Image path must stay inside the project: {path}")
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in hashes:
                print(f"Skipping duplicate: {record['path']}")
                continue
            with Image.open(path) as image:
                image.verify()
            hashes.add(digest)
            valid.append(dict(record, sha256=digest))
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
            print(f"Skipping unreadable image {record['path']}: {error}")
    if not valid:
        raise ValueError("No valid images. Run python -m scripts.prepare_data first.")
    model = load_model(device=device, offline=offline)
    batches = []
    for start in range(0, len(valid), batch_size):
        with ExitStack() as stack:
            images = []
            for record in valid[start:start + batch_size]:
                image = stack.enter_context(Image.open(ROOT / record["path"]))
                rgb = ImageOps.exif_transpose(image).convert("RGB")
                stack.callback(rgb.close)
                images.append(rgb)
            batches.append(model.encode(images, convert_to_numpy=True, show_progress_bar=False))
        print(f"Encoded {min(start + batch_size, len(valid))}/{len(valid)} images", flush=True)
    embeddings = normalize(np.concatenate(batches))
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    # A unique array plus atomic manifest replacement keeps an older index usable
    # if a rebuild is interrupted between writes.
    embedding_file = f"embeddings-{uuid.uuid4().hex}.npy"
    np.save(index_dir / embedding_file, embeddings, allow_pickle=False)
    manifest = {
        "format_version": 1,
        "model_id": MODEL_ID,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "embeddings_file": embedding_file,
        "images": valid,
    }
    temporary = index_dir / "index_manifest.json.tmp"
    temporary.write_text(json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    temporary.replace(index_dir / "index_manifest.json")
    return len(valid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=ROOT / "data" / "metadata.json")
    parser.add_argument("--index-dir", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    try:
        count = build_index(args.metadata, args.index_dir, args.batch_size, args.device, args.offline)
        print(f"Saved index with {count} images to {args.index_dir}")
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Indexing failed: {error}\n")


if __name__ == "__main__":
    main()

