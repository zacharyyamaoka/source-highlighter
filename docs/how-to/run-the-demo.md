# Run the demo

A local playground: every source kind, every style, colour, zoom, labels and `focus(id)`.

```bash
uv run python scripts/build_demo.py
python3 -m http.server 8763 --bind 127.0.0.1 --directory /home/bam/source-highlighter/demo
```

`build_demo.py` copies the module, PDF.js and the sources into `demo/` (gitignored). The page has a source
picker (PDF / IMAGE / HTML / TWIN / TEXT), a style picker, colour, zoom, labels, and a Location list that
calls `focus(id)`.
