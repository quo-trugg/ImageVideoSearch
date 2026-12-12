# Prototype Status

Verified on 2026-12-12 with Windows, Python 3.14.0rc3, and CPU PyTorch 2.15.0+cpu. CUDA was unavailable to the installed PyTorch build. Full installed versions are in `requirements-lock.txt`.

## Completed

- Created `.venv` and installed retrieval dependencies.
- Downloaded 25 Commons images across five discovery topics and saved attribution metadata.
- Loaded pretrained CLIP and verified a text embedding with shape `(1, 512)`.
- Encoded all 25 images, saved the local index, and loaded it successfully.
- Ran three text searches using only cached model files.
- Passed five unit tests for cosine ranking, ties, invalid inputs, missing indexes, and metadata row alignment.
- `pip check` reported no broken requirements.
- Confirmed a blank command-line query is rejected with an actionable message.

## Initial Retrieval Observations

| Query | Top three results' discovery topics | Query encoding and ranking, single observation |
| --- | --- | --- |
| a golden retriever | golden retriever, golden retriever, golden retriever | 0.0230 seconds |
| a waterfall | waterfall, waterfall, waterfall | 0.0140 seconds |
| a bicycle | bicycle, bicycle, bicycle | 0.0119 seconds |

These measurements exclude startup, model loading, and index loading. They are smoke checks on a tiny collection, not a latency benchmark. Topic matches are observations from metadata, not manually judged Precision@5. The full returned titles, paths, and scores are in `prototype-smoke-results.json`.

## Remaining

- Confirm deadline, submission details, query-language needs, and additional grading criteria.
- Build an interactive interface with a ranked gallery, enlarged previews, and attribution links.
- Expand and review the collection before formal relevance evaluation.
- Prepare report or slides, demo video, and final ZIP.
