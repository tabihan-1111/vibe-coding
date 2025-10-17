# Korean Greeting Demo

This folder contains a minimal [Gradio](https://gradio.app) web app that returns a short Korean greeting.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate         # On Windows
source .venv/bin/activate      # On macOS/Linux
pip install -r requirements.txt
python app.py
```

The interface opens in your browser. Enter a name and the app responds with a greeting in Korean. Leave the field blank to receive a generic greeting.

## Development notes

- The UI strings stay mostly ASCII to render reliably on Windows consoles; only the greeting itself uses Korean characters per the project goal.
- Pass `share=True` to `demo.launch()` if you need a temporary public link.
