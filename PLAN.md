# Project Plan: Semantic Image Search

## Objective

Build an interactive application where users enter a natural-language query and browse relevant images from a local collection. Example: searching for “a dog playing on the beach” returns a ranked gallery of matching images.

This plan follows `requirements.md`. Image search alone satisfies the assignment; video and sketch search are optional extensions.

## Scope

### Minimum viable submission

- Text query input and Search button.
- Ranked image gallery with enlarged previews.
- Configurable number of results.
- Precomputed image embeddings stored locally.
- Clear loading states and useful error messages.
- Setup and run instructions, demo video, and short report or slide deck.

### Optional extensions, after the core works

1. Image upload for image-to-image search.
2. Example queries and search timing.
3. Category filters if suitable metadata is available.
4. Combined text-and-image queries.

Defer video retrieval, sketch search, model training, authentication, and cloud deployment unless time remains or course guidance requires them.

## Proposed Technology

| Component | Choice | Reason |
| --- | --- | --- |
| Language | Python | One language for retrieval and interface |
| Interface | Gradio | Text inputs, image gallery, and previews |
| Model | `sentence-transformers/clip-ViT-B-32` | Pretrained text and image embeddings in a shared space |
| Model wrapper | Sentence Transformers | Common API for encoding queries and images |
| Ranking | NumPy cosine similarity | Simple exact search for a small collection |
| Image loading | Pillow | Load and validate images |
| Storage | NumPy embeddings and JSON metadata | Easy to inspect and distribute |

Start with 500–2,000 images. Confirm performance on the available computer before expanding the collection. Record tested dependency versions during implementation.

References:

- [Sentence Transformers image search](https://www.sbert.net/examples/sentence_transformer/applications/image-search/README.html)
- [CLIP model card](https://huggingface.co/sentence-transformers/clip-ViT-B-32)
- [Gradio components](https://gradio.app/docs/gradio/introduction)

## Retrieval Design

### Offline indexing

1. Load image paths and source metadata.
2. Validate images and report unreadable files.
3. Encode images using the pretrained CLIP model.
4. Normalize embeddings to unit length.
5. Save embeddings and an ordered metadata manifest.

### Interactive search

1. Validate and trim the user's text query.
2. Encode and normalize the query using the matching CLIP text encoder.
3. Compute dot products against normalized image embeddings; these equal cosine similarities.
4. Select the top results and resolve their metadata.
5. Display images in ranked order with previews.

Load the model and saved index once per application process. Store the model identifier, image paths, and index format version with the index. Detect a missing or incompatible index and explain how to rebuild it. Treat similarity scores as ranking signals, not probabilities.

## Data Plan

- [ ] Select a collection with enough variety in objects, scenes, colors, and actions.
- [ ] Check usage terms and redistribution permissions before including images in the ZIP.
- [ ] Record source URLs, attribution, and applicable license information.
- [ ] Create a reproducible download or preparation script if images cannot be redistributed.
- [ ] Use relative paths so the project works after extraction on another machine.
- [ ] Check duplicates and unreadable images.
- [ ] Freeze a collection version for evaluation and the demo.

Suggested metadata fields: image ID, relative path, source URL, attribution, license, and optional category.

## Proposed Repository Structure

```text
app.py
requirements.txt
src/
    encoder.py
    indexer.py
    search.py
scripts/
    build_index.py
data/
    images/
    metadata.json
artifacts/
    embeddings.npy
    index_manifest.json
tests/
README.md
PLAN.md
docs/
    report.md
    demo-script.md
    ai-use-log.md
```

This is a proposed structure; implement only the modules needed to keep responsibilities clear.

## Milestones and Acceptance Criteria

### 1. Confirm scope and prepare the collection

- [ ] Confirm deadline, available hardware, query language, and any additional grading criteria.
- [x] Select and document a starter image collection (25 Commons images; final collection expansion remains).
- [x] Set up a Python environment and dependencies.
- [x] Test model loading and encoding on a small sample.

**Done when:** sample images load, source information is recorded, and one text query and one image can be encoded successfully.

### 2. Build a retrieval prototype

- [x] Implement image validation and batch encoding.
- [x] Save embeddings and ordered metadata.
- [x] Implement normalized-vector ranking and top-k selection.
- [x] Add a command-line indexing entry point with progress reporting.
- [x] Try several queries before building the interface.

**Done when:** a command-line query returns sensible ranked image paths from the saved index without re-encoding the collection.

### 3. Build the interactive interface

- [x] Add query input, Search button, and result-count control.
- [x] Implement a ranked gallery with enlarged previews (visual browser verification remains).
- [x] Add example queries and loading feedback.
- [x] Handle blank queries, missing indexes, corrupt images, and oversized result counts.
- [x] Ensure repeated searches reuse the loaded model and index.

**Done when:** a user can launch the application, submit queries, and browse results without changing source code.

### 4. Evaluate and stabilize

- [ ] Prepare approximately 20 queries covering varied concepts.
- [ ] Define relevance criteria before judging results.
- [ ] Manually label the top five results per query and calculate Precision@5.
- [ ] Record individual query results and mean Precision@5.
- [ ] Measure indexing time, startup time, and warm search latency separately.
- [ ] Record hardware, collection size, and tested dependency versions.
- [ ] Include failed matches and limitations in the report.
- [ ] Test ranking with known vectors and check image-to-metadata alignment.
- [ ] Verify error handling and a clean setup from documented instructions.

**Done when:** evaluation results are reproducible and the complete search flow works on the target computer.

Precision@5 = number of relevant results among the first five / 5. Treat this small manual evaluation as a project check rather than a general benchmark.

### 5. Prepare and verify the submission

- [ ] Complete README setup, data preparation, indexing, and launch instructions.
- [ ] Explain first-run model downloads and subsequent local operation.
- [ ] Write the report or slide deck.
- [ ] Record the demo video.
- [ ] Assemble `<Student ID>.zip`.
- [ ] Extract the ZIP into a fresh directory and follow the README.
- [ ] Confirm the video plays and every required deliverable is included.

**Done when:** the extracted submission can be set up and run using only the supplied instructions and documented downloads.

## Suggested Effort Allocation

These are planning estimates, not calendar commitments. Adjust after confirming the deadline and hardware.

| Work | Share of available time |
| --- | --- |
| Collection and environment | 15% |
| Retrieval prototype | 25% |
| Interface | 25% |
| Evaluation and fixes | 20% |
| Documentation, demo, and packaging | 15% |

Reach a working text-to-image demo before spending time on optional features. Keep the final documentation and packaging allocation reserved.

## Risks and Responses

| Risk | Response |
| --- | --- |
| Initial indexing is slow | Start with a small collection, encode in batches, and save embeddings |
| Downloads fail during the demo | Download and cache the model and prepare the collection in advance |
| Results are weak for detailed queries | Evaluate early; document limitations and use a varied collection |
| Collection cannot be redistributed | Supply a reproducible preparation script and attribution |
| Image paths and embeddings become misaligned | Save ordered metadata with the index and validate alignment |
| Features delay the submission | Finish text search and required deliverables before extensions |

## Report or Slide Outline

1. Problem and supported user workflow.
2. Collection, source, size, and attribution.
3. Retrieval core: CLIP encoders, saved embeddings, cosine ranking.
4. Interface screenshots and usage instructions.
5. Evaluation procedure, relevance results, and measured performance.
6. Limitations and possible improvements.
7. AI tools used and their specific contributions.
8. Setup and reproduction instructions or a reference to the README.

## Demo Outline

1. Open the application and briefly identify the image collection.
2. Enter a text query and run a search.
3. Browse ranked results and open an enlarged preview.
4. Try another query covering a different concept.
5. Demonstrate optional image search only if implemented.
6. Briefly identify the retrieval core and one observed limitation.

## AI Use Log

The assignment requires disclosure of AI tools and what they were used for. Maintain `docs/ai-use-log.md` during implementation rather than reconstructing it at the end.

Initial entry:

| Date | Tool | Use |
| --- | --- | --- |
| 2026-12-12 | OpenAI Codex | Inspected repository requirements, proposed project scope and architecture, and drafted this implementation plan |

Add later assistance with coding, debugging, evaluation, or writing as it occurs. Separately identify the pretrained CLIP retrieval model and its implementation library in the report.

## Decisions Still Open

- Submission deadline and student ID.
- Available hardware and whether the demo must run without network access.
- Final collection and redistribution approach.
- Required query language; start with English unless another language is needed.
- Whether image-to-image search fits the remaining time.
- Report versus slide deck, and any course-specific length or video requirements.

## Immediate Next Step

The starter collection, command-line retrieval prototype, and Gradio interface are implemented. See `docs/prototype-status.md` for checks performed and remaining visual verification. Next, check the gallery in a browser, expand the collection, and prepare formal relevance evaluation.
