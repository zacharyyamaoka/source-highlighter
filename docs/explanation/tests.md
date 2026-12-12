# How the tests measure

```mermaid
flowchart LR
  oracle["<b>Outside oracle</b><br/>pdfium page sizes · Pillow sizes<br/>pdfplumber character boxes<br/>markdownify round-trip truth"] --> compare{"measure,<br/>never presence"}
  static["Static form<br/>predicted pixel values"] --> compare
  live["Live form<br/>getBoundingClientRect at two zooms"] --> compare
  compare --> verdict(["Python rectangles = JS rectangles<br/>= the oracle's rectangles"])
```

The suite measures, never asserts presence.

```bash
uv run pytest -q
```

They measure, not assert presence: predicted pixel values for every static style, `getBoundingClientRect` of
every drawn mark against rectangles computed outside the module (pdfium page sizes, Pillow image sizes, the
test's own DOM ranges, pdfplumber's character boxes for PDF quotes) at two zoom levels, and Python-vs-JS
rectangles for the same input. The check runs against a local fixture server; the viewer tests drag every panel
boundary and re-measure it after a reload. Nothing skips: the eRob80 and CubeMars screenshots are committed as 800-px
bands around their Locations (`scripts/crop_snapshots.py`). `scripts/make_fixtures.py` regenerates the Locations.
`tests/test_acceptance.py` is the ruler (oracle: markdownify's round-trip truth in `tests/fixtures/roundtrip/`).
The docs workflow runs the whole suite on every push; its result is the check on the commit.
