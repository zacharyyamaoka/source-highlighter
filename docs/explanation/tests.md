# How the tests measure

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
The Pages workflow runs the whole suite on every push and the landing page shows the result, per test, with the commit.
