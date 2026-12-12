"""Download a small attributed Wikimedia Commons collection.

The first run discovers images by topic; later runs reuse metadata.json to
keep the same image selection. This is a starter collection, not a benchmark.
"""

import argparse
from datetime import datetime, timezone
from html import unescape
import io
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image

from src.encoder import ROOT

API = "https://commons.wikimedia.org/w/api.php"
CATEGORIES = ["golden retriever", "domestic cat", "waterfall", "bicycle", "sunset"]
USER_AGENT = "CS419ImageSearch/0.1 (educational local image retrieval; Python urllib)"


def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=45) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def text(value):
    return unescape(re.sub(r"<[^>]+>", " ", value)).strip()


def discover(category, count):
    params = dict(action="query", format="json", generator="search",
                  gsrsearch=f"{category} filetype:bitmap", gsrnamespace=6, gsrlimit=50,
                  prop="imageinfo", iiprop="url|extmetadata|mime", iiurlwidth=640)
    selected = []
    while len(selected) < count:
        payload = json.loads(fetch(API + "?" + urlencode(params)))
        if "error" in payload:
            raise ValueError(f"Commons API error: {payload['error']}")
        for page in payload.get("query", {}).get("pages", {}).values():
            info = page.get("imageinfo", [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = meta.get("LicenseShortName", {}).get("value", "")
            if info.get("mime") not in {"image/jpeg", "image/png"}:
                continue
            if not (license_name.startswith(("CC BY", "CC0")) or license_name == "Public domain"):
                continue
            selected.append({
                "id": str(page["pageid"]),
                "path": f"data/images/{page['pageid']}.jpg",
                "title": page["title"],
                "category": category,
                "source_url": info["descriptionurl"],
                "download_url": info.get("thumburl", info["url"]),
                "attribution": text(meta.get("Artist", {}).get("value", "See source page")),
                "credit": text(meta.get("Credit", {}).get("value", "")),
                "license": license_name,
                "license_url": meta.get("LicenseUrl", {}).get("value", ""),
                "changes": "Downloaded thumbnail, converted to RGB JPEG for local retrieval.",
            })
            if len(selected) >= count:
                break
        if "continue" not in payload:
            break
        params.update(payload["continue"])
    if len(selected) < count:
        raise ValueError(f"Only found {len(selected)} eligible images in {category}; requested {count}.")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-category", type=int, default=5, help="First discovery only; default 25 images total")
    args = parser.parse_args()
    if args.per_category < 1:
        parser.error("--per-category must be positive")
    metadata_path = ROOT / "data" / "metadata.json"
    try:
        if metadata_path.exists():
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            print("Reusing frozen selection from data/metadata.json", flush=True)
        else:
            images = {}
            for category in CATEGORIES:
                print(f"Discovering {category}...", flush=True)
                for image in discover(category, args.per_category):
                    images.setdefault(image["id"], image)
            metadata = {"source": "Wikimedia Commons", "selected_at": datetime.now(timezone.utc).isoformat(),
                        "images": list(images.values())}
            metadata_path.parent.mkdir(parents=True, exist_ok=True)
            metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
        for i, record in enumerate(metadata["images"], 1):
            path = (ROOT / record["path"]).resolve()
            if not path.is_relative_to((ROOT / "data" / "images").resolve()):
                raise ValueError("Download path must stay in data/images.")
            if path.exists():
                with Image.open(path) as image:
                    image.verify()
                continue
            with Image.open(io.BytesIO(fetch(record["download_url"]))) as image:
                rgb = image.convert("RGB")
                path.parent.mkdir(parents=True, exist_ok=True)
                temporary = path.with_suffix(".tmp")
                rgb.save(temporary, format="JPEG", quality=90)
                rgb.close()
                temporary.replace(path)
            print(f"Downloaded {i}/{len(metadata['images'])}: {record['title']}", flush=True)
            time.sleep(0.25)
        print(f"Collection ready: {len(metadata['images'])} images.")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Preparation failed: {error}\n")


if __name__ == "__main__":
    main()

