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

## Interactive Interface

Implemented `app.py` with a query box, Search button and Enter submission, result-count slider, example queries, ranked gallery with preview support, per-session selection state, and selected-image source and license details. The search service reuses its model and index across queued requests. Search errors clear previous results and attribution.

Verified with Gradio 6.33.0:

- The local app configuration endpoint returned HTTP 200.
- Live `/search` API calls returned 5 waterfall images, 3 golden-retriever images, and 25 bicycle-query results as requested.
- A blank query returned an explanatory message and cleared gallery and credits; a subsequent valid query succeeded.
- Returned gallery image files were successfully downloaded through the app and validated with Pillow.
- Attribution output contained original Commons links and similarity information.
- All 9 unit tests passed, including model/index reuse, missing-result-image handling, and attribution escaping. `pip check` passed.

The first live search took 9.73 seconds including model loading; subsequent observed searches took 0.05 and 0.16 seconds. These are individual smoke observations, not a benchmark.

Browser automation could not connect to its native runtime. Visual layout, mobile layout, actual preview clicks, example selection, Enter submission, and credit changes when switching preview images still require a browser check. The live API checks do not establish those interactions.

## Remaining

- Confirm deadline, submission details, query-language needs, and additional grading criteria.
- Visually verify the gallery and preview/credit interactions in a browser.
- Expand and review the collection before formal relevance evaluation.
- Prepare report or slides, demo video, and final ZIP.
