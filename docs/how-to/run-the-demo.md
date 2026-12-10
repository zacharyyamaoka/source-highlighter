# Run the demo

A local playground: every source kind, every style, colour, zoom, labels and `focus(id)`.

```bash
uv run python scripts/build_demo.py
python3 -m http.server 8763 --bind 127.0.0.1 --directory /home/bam/source-highlighter/demo
```

`build_demo.py` copies the module, PDF.js and the sources into `demo/` (gitignored). The page has a source
picker (PDF / IMAGE / HTML / TWIN / TEXT), a style picker, colour, zoom, labels, and a Location list that
calls `focus(id)`.

<figure markdown>
![The demo page: source and style pickers along the top, the Locations list on the left, the J60 PDF with four highlights](../assets/demo.jpg)
<figcaption>The demo as it opens: the J60 PDF, four Locations highlighted, the list on the left calls <code>focus(id)</code>.</figcaption>
</figure>
