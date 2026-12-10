# Reference

## At a glance

<!-- Moved from the README's ## API (2026-12-10, package standard: the README is a light map). tests/test_api.py holds one test per promise here. -->

One line per promise; the full reference, generated from the code, is [Reference](https://zacharyyamaoka.github.io/source-highlighter/reference/).

**Python** — `from source_highlighter import …`
- `highlight(source, locations) → Highlighted` — source: a `Source`, a file path, or an http(s) URL (a link; fetched only when drawn)
- `highlight(highlighted, more) → Highlighted` — a new value with the locations added (exact duplicates dropped); the old one unchanged
- `Source.highlight(locs)` / `Highlighted.highlight(more)` — the same, chained
- locations: a selector (`PageBox`, `Page`, `TextQuote`, `TextPosition`, `XPath`, `Css`, `TableCell`, `Note`), its compact string (`page=2&xywh=percent:…`) or a contract §2 dict — all draw the same; `Source` and the selectors are source_capture's, re-exported
- `Highlighted.save(path, style, color=, opacity=, padding=, label=) → RenderResult(outputs, marks, unresolved)` — the style is for this drawing only; `STYLES` = highlight, box, underline, spotlight, blackout
- what it writes: PDF → a PNG per marked page, or to `.pdf` a vector-marked PDF; image → a same-size image; HTML → a PNG laid out by headless Chromium; text → a self-contained `.html` (or PNG)
- a location it cannot place → `result.unresolved` with the reason, never guessed
- `Highlighted.show(style) → Path` — writes an HTML page and opens it (browser, notebook, or nothing when headless / under pytest)
- `render(path | Source, locations, style, out) → RenderResult` — the same drawing from contract §2 dicts or a JSON file

**CLI**
- `source-highlighter SOURCE --locations L.json --style S --out OUT` → the file, and `{outputs, marks, unresolved}` as JSON
- `source-highlighter check refs.json --out statuses.json` → each Reference live / deviated / unreachable → dead / link-only, with why
- `source-highlighter view refs.json --port 0` → Lens served on 127.0.0.1, URL printed, no browser opened
- `source-highlighter state refs.json --out state.json` → sizes and statuses for a static folder, no machine paths

**JS / viewers**
- `highlight(el, {source, locations, style})` (ES module) → a handle; `await handle.ready` → `{marks, unresolved}`
- `open.html?src=…&where=…` → the stored copy opened at the cited place, marked; no server code
- `scripts/vendor.py --into DIR` → open.html, Lens, Peek, the module and pdf.js, pinned by sha256 in `VENDOR.json` (`--check DIR`)

Generated from the code's docstrings. `Source` and the selectors are
[source_capture](https://github.com/zacharyyamaoka/source_capture)'s (PEP 0001), re-exported here; their reference lives there.

## CLI

```text
source-highlighter SOURCE --locations L.json --style STYLE --out OUT.png
    [--color --opacity --padding --width --label --page N --scale S --twin shot.jpg --pdf marked.pdf
     --layout-width W --markdown rendered]
source-highlighter check refs.json --out statuses.json [--vault DIR]
source-highlighter view refs.json --port 0 [--statuses statuses.json] [--vault DIR]
```

The first form prints `{"outputs", "marks", "unresolved"}` as JSON; see [Use it](../how-to/use-it.md).

## `render`

::: source_highlighter.render.render

## Geometry types

::: source_highlighter.geometry
    options:
      members: [STYLE_DEFAULTS, STYLES, Style, Rect, Mark, Unresolved, RenderResult, normalize_style]

## `highlight` and `Highlighted` (Source in, Highlighted out)

::: source_highlighter.api

::: source_highlighter.highlighted
