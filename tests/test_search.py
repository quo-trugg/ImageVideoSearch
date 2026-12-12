import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from src.search import load_index, normalize, rank


class SearchTests(unittest.TestCase):
    def test_cosine_ranking_ignores_vector_magnitude(self):
        result = rank([[0, 10], [3, 0], [-1, 0]], [1, 0], 10)
        self.assertEqual([i for i, _ in result], [1, 0, 2])
        np.testing.assert_allclose([score for _, score in result], [1, 0, -1])

    def test_ties_preserve_metadata_order(self):
        self.assertEqual([i for i, _ in rank([[1, 0], [1, 0]], [1, 0])], [0, 1])

    def test_bad_vectors_and_result_count(self):
        for vector in ([0, 0], [float("nan"), 1], [float("inf"), 1]):
            with self.assertRaises(ValueError):
                normalize(vector)
        with self.assertRaises(ValueError):
            rank([[1, 0]], [1, 0], 0)
        with self.assertRaises(ValueError):
            rank([[1, 0]], [1, 0, 0])

    def test_missing_index_has_actionable_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "src.indexer"):
                load_index(directory)

    def test_rejects_metadata_row_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            np.save(path / "embeddings.npy", [[1, 0]])
            (path / "index_manifest.json").write_text(json.dumps({
                "format_version": 1, "images": [], "embeddings_file": "embeddings.npy",
            }))
            with self.assertRaisesRegex(ValueError, "rows"):
                load_index(path)


if __name__ == "__main__":
    unittest.main()
