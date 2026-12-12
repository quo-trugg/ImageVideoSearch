"""Interactive local image search: python app.py --offline"""

import argparse
import os
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("GRADIO_TEMP_DIR", str(Path(__file__).resolve().parent / ".cache" / "gradio"))

import gradio as gr

from src.encoder import ROOT
from src.interface import SearchService, image_details, run_search

CSS = """
.gradio-container { max-width: 1120px !important; margin: auto; }
#intro { padding: 18px 0 4px; }
#intro h1 { font-size: 2.4rem; letter-spacing: -0.035em; }
.image-credit { padding: 8px 4px; overflow-wrap: anywhere; }
.image-credit h3 { font-size: 1.05rem; margin-bottom: 8px; }
.image-credit p { margin: 6px 0; }
.image-credit a { text-decoration: underline; }
.credit-note { opacity: 0.75; font-size: 0.9rem; }
"""


def create_app(service=None):
    service = service if service is not None else SearchService()
    with gr.Blocks(title="Image Explorer", analytics_enabled=False) as demo:
        gr.Markdown("# Image Explorer\nFind a moment, a place, or a subject. Describe it in English and explore the closest images in this collection.", elem_id="intro")
        with gr.Row():
            query = gr.Textbox(label="What would you like to find?", placeholder="Try: a waterfall surrounded by mountains", scale=5, max_lines=3)
            button = gr.Button("Search images", variant="primary", scale=1)
        count = gr.Slider(1, 25, value=5, step=1, label="Number of results")
        gr.Examples(["a golden retriever", "a cat outdoors", "a waterfall", "a bicycle", "sunset over water"], inputs=query, label="Try a search")
        status = gr.Markdown("Ready to explore. The first search may take a moment while the search model loads.")
        gallery = gr.Gallery(label="Search results", columns=3, height=520, object_fit="cover", allow_preview=True, preview=False, buttons=["fullscreen"], interactive=False)
        details = gr.HTML("")
        results = gr.State([])

        def search_images(query_text, result_count):
            return run_search(service, query_text, result_count)

        def select_image(records, event: gr.SelectData):
            index = event.index
            if isinstance(index, (tuple, list)):
                index = index[0]
            if not event.selected or not isinstance(index, int) or not 0 <= index < len(records):
                return ""
            return image_details(records[index], index)

        gr.on(triggers=[button.click, query.submit], fn=search_images, inputs=[query, count],
              outputs=[gallery, status, results, details], api_name="search", concurrency_limit=1, concurrency_id="retrieval")
        gallery.select(select_image, inputs=results, outputs=details, api_name=False, queue=False)
        with gr.Accordion("About this collection", open=False):
            gr.Markdown("This development collection contains 25 Wikimedia Commons images covering dogs, cats, waterfalls, bicycles, and sunsets. Searches always return the closest available images, even when the collection has no good match.\n\nSelect a result for author, source, and license information. The first result's credit appears by default. Search time includes model loading on the first query.")
    return demo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Use only cached model files")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--index-dir", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    app = create_app(SearchService(args.index_dir, args.device, args.offline))
    app.queue(default_concurrency_limit=1).launch(
        server_name="127.0.0.1", server_port=args.port, share=False,
        allowed_paths=[str(ROOT / "data" / "images")],
        css=CSS, theme=gr.themes.Soft(primary_hue="teal", neutral_hue="slate"),
    )


if __name__ == "__main__":
    main()
