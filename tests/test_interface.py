from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image

from src.encoder import ROOT
from src.interface import SearchService, image_details, run_search


class InterfaceTests(unittest.TestCase):
    def test_blank_query_does_not_load_model(self):
        with patch("src.interface.load_model") as loader:
            gallery, status, records, details = run_search(SearchService(), "  ", 5)
        loader.assert_not_called()
        self.assertEqual((gallery, records, details), ([], [], ""))
        self.assertIn("Enter a description", status)

    def test_repeated_searches_reuse_model_and_index_and_clamp_count(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            path = Path(directory) / "sample.jpg"
            Image.new("RGB", (8, 8), "blue").save(path)
            record = {"path": path.relative_to(ROOT).as_posix(), "title": "Sample"}
            manifest = {"model_id": "test-model", "images": [record]}
            model = Mock()
            model.encode.return_value = np.array([[1, 0]])
            with patch("src.interface.load_index", return_value=(manifest, np.array([[1, 0]]))) as index_loader, patch("src.interface.load_model", return_value=model) as model_loader:
                service = SearchService(offline=True)
                first, _, total = service.search("blue", 25)
                service.search("water", 1)
                self.assertEqual((len(first), total), (1, 1))
                index_loader.assert_called_once()
                model_loader.assert_called_once_with("test-model", "cpu", True)
                self.assertEqual(model.encode.call_count, 2)
                path.unlink()
                with self.assertRaisesRegex(ValueError, "missing or unreadable"):
                    service.search("blue", 1)

    def test_failed_search_clears_results_and_attribution(self):
        service = Mock()
        service.search.side_effect = ValueError("Index missing. Run python -m src.indexer first.")
        gallery, status, records, details = run_search(service, "dog", 5)
        self.assertEqual((gallery, records, details), ([], [], ""))
        self.assertIn("src.indexer", status)

    def test_attribution_escapes_content_and_rejects_script_links(self):
        html = image_details({"title": "<script>bad</script>", "attribution": "<img src=x>",
                              "source_url": "javascript:alert(1)", "license": "CC BY 4.0",
                              "license_url": "https://creativecommons.org/licenses/by/4.0/", "score": 0.3})
        self.assertNotIn("<script>", html)
        self.assertNotIn("javascript:", html)
        self.assertNotIn("<img", html)
        self.assertIn("https://creativecommons.org/licenses/by/4.0/", html)
        self.assertIn("&lt;script&gt;", html)


if __name__ == "__main__":
    unittest.main()
