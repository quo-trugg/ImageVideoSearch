# AI Use Log

| Date | Tool | Use |
| --- | --- | --- |
| 2026-12-12 | OpenAI Codex | Inspected assignment files; proposed scope, architecture, milestones, and evaluation; drafted PLAN.md. |
| 2026-12-12 | OpenAI Codex | Implemented the starter image downloader, CLIP indexing and command-line search, retrieval tests, and setup documentation; ran environment and prototype checks. |
| 2026-12-12 | OpenAI Codex | Built the Gradio search gallery, preview and attribution callbacks, reusable search service, and interface tests; verified the running app through its HTTP API. Browser automation was unavailable, so visual interaction checks remain. |

The retrieval core uses the pretrained `sentence-transformers/clip-ViT-B-32` model through Sentence Transformers and NumPy cosine ranking. No fine-tuning is performed. This model is part of the application and should be disclosed separately from development assistance.

Continue recording assistance with implementation, debugging, evaluation, and report preparation. Report only validations actually completed; retain limitations and failed observations where relevant.
