"""Search service and presentation helpers shared by the Gradio callbacks."""

from html import escape
from pathlib import Path
from time import perf_counter
from urllib.parse import urlparse

from PIL import Image

from src.encoder import ROOT, load_model
from src.search import load_index, rank


class SearchService:
    """Reuse one model and index across queued searches."""

    def __init__(self, index_dir=ROOT / "artifacts", device="cpu", offline=False):
        self.index_dir = Path(index_dir)
        self.device = device
        self.offline = offline
        self.model = None
        self.manifest = None
        self.embeddings = None

    def search(self, query, top_k):
        query = (query or "").strip()
        if not query:
            raise ValueError("Enter a description to search for images.")
        if int(top_k) < 1:
            raise ValueError("Choose at least one result.")
        started = perf_counter()
        if self.model is None:
            manifest, embeddings = load_index(self.index_dir)
            model = load_model(manifest["model_id"], self.device, self.offline)
            self.manifest, self.embeddings, self.model = manifest, embeddings, model
        vector = self.model.encode([query], convert_to_numpy=True)[0]
        results = []
        for index, score in rank(self.embeddings, vector, int(top_k)):
            record = self.manifest["images"][index]
            path = (ROOT / record["path"]).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError("The image index needs rebuilding. Run python -m src.indexer.")
            try:
                with Image.open(path) as image:
                    image.verify()
            except (OSError, Image.DecompressionBombError) as error:
                raise ValueError("A result image is missing or unreadable. Run python -m scripts.prepare_data, then python -m src.indexer and restart the app.") from error
            results.append(dict(record, score=score))
        return results, perf_counter() - started, len(self.embeddings)


def safe_link(label, url):
    if urlparse(url or "").scheme not in {"https", "http"}:
        return escape(label)
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def image_details(record, position=0):
    title = record.get("title", "Image").removeprefix("File:")
    author = escape(record.get("attribution") or "See source page")
    source = safe_link("View original on Wikimedia Commons", record.get("source_url", ""))
    license_link = safe_link(record.get("license") or "See source license", record.get("license_url", ""))
    changes = escape(record.get("changes", ""))
    return (
        f'<div class="image-credit"><h3>#{position + 1} · {escape(title)}</h3>'
        f'<p>By {author} · {license_link}</p><p>{source}</p>'
        f'<p class="credit-note">{changes}</p>'
        f'<p class="credit-note">Similarity: {record["score"]:.3f} (not a probability)</p></div>'
    )


def run_search(service, query, top_k):
    """Return gallery, status, per-session results, and selected-image credit."""
    try:
        results, elapsed, total = service.search(query, top_k)
        gallery = [(str(ROOT / item["path"]), f"#{i + 1} · {item.get('category', 'Image')}")
                   for i, item in enumerate(results)]
        status = f"Showing **{len(results)} of {total} images** · {elapsed:.2f} s. Select an image to enlarge it and see its source."
        details = image_details(results[0]) if results else "No matching images in the collection."
        return gallery, status, results, details
    except (ValueError, OSError, KeyError) as error:
        return [], "Search could not run. " + escape(str(error)), [], ""
    except Exception:
        # Keep the app usable after a model/runtime failure; retain diagnostics
        # in the local terminal without exposing internals in the interface.
        import logging

        logging.exception("Image search failed")
        return [], "Search could not run. Check that the model is downloaded and the index is built; see the terminal for details.", [], ""

