# ImageVideoSearch

Semantic image search for CS419. Search a local image collection using English text, pretrained CLIP embeddings, and cosine similarity through an interactive Gradio gallery or the command line.

## Setup (PowerShell)

Use a standard 64-bit CPython installation with compatible PyTorch wheels. Development initially uses Python 3.14.0rc3 on Windows; see `requirements-lock.txt` for the installed dependency snapshot.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `python` opens the Microsoft Store or fails through a Windows alias, use the full path to your installed interpreter for the first command. No environment activation is needed for the commands below.

## Prepare the starter collection

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_data
```

This downloads 25 Wikimedia Commons thumbnails selected across five topics. `data/metadata.json` freezes the image selection and records sources, authors, licenses, and download URLs. Subsequent runs reuse that selection and skip existing valid files. Images are saved under `data/images/` and excluded from Git.

See [data/README.md](data/README.md) for collection scope and attribution details. Network access is required for preparation and the initial model download.

## Build the image index

```powershell
.\.venv\Scripts\python.exe -m src.indexer
```

The first run downloads `sentence-transformers/clip-ViT-B-32` into `.cache/`. Indexing validates images, skips byte-identical duplicates, encodes images in batches on the CPU, and saves normalized vectors and their ordered metadata in `artifacts/`. Rebuild after changing the collection. Each rebuild writes a new embedding array; old arrays can be removed once they are no longer referenced by `index_manifest.json`.

## Open the interactive gallery

```powershell
.\.venv\Scripts\python.exe app.py --offline
```

Open **http://127.0.0.1:7860** in your browser. Enter a description or choose an example, choose the number of results, and click **Search images** or press Enter. Click a result to enlarge it and view its author, license, and original source link below the gallery.

The first search loads the model and index; later searches reuse them. Invalid queries clear the previous results and show guidance. The app binds to your local computer and does not create a public sharing link. Stop it with Ctrl+C in its terminal. If port 7860 is in use, add `--port 7861` and open that port instead.

Omit `--offline` if the model has not been downloaded yet. Prepare the collection and build the index before searching. Restart the app after rebuilding the index so it loads the updated collection.

## Command-line search

```powershell
.\.venv\Scripts\python.exe -m src.search "a golden retriever" --top-k 5
.\.venv\Scripts\python.exe -m src.search "a waterfall" --top-k 3
```

Results are printed as JSON with local image paths, similarity scores, and source metadata. Scores measure similarity, not confidence probabilities.

After the model is cached, add `--offline` to indexing or search to require local model files. Use `--device cuda` only if a compatible GPU and PyTorch installation are available; CPU is the default.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

Tests cover cosine ranking, stable ties, invalid vectors, missing indexes, metadata alignment, model reuse, missing result images, error recovery, and safe attribution rendering without downloading the model.

## Project documents

- [Assignment](requirements.md)
- [Implementation plan](PLAN.md)
- [AI use log](docs/ai-use-log.md)

Retrieval core: the pretrained CLIP ViT-B/32 model through Sentence Transformers, with NumPy exact cosine ranking. No model training or paid API is required. The starter collection is a development sample, not an evaluated benchmark or the final submission collection.
