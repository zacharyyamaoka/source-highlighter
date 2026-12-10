# System

The parts and how data flows through them, at a glance. Three things go in (a source, where to mark, how to mark
it); a place is anchored either by geometry or by its text; then it is painted once, either burned into a static
file or drawn live in a browser. Drawn by hand from the code: keep it true when the code moves.

<!-- --8<-- [start:diagram] -->
```mermaid
flowchart TB
  caller[["datasheet-extractor · markdownify<br/>decide <b>what</b> to mark"]]
  subgraph IN["What comes in"]
    direction LR
    src(["<b>Source</b><br/>file · URL · text<br/><i>source_capture</i>"])
    loc(["<b>Locations</b><br/>8 selectors → contract §2 dicts"])
    sty(["<b>Style</b><br/>highlight · box · underline<br/>spotlight · blackout"])
  end
  caller -.-> loc
  src & loc & sty --> hl["<b>highlight()</b> → Highlighted<br/><i>highlights accumulate, style picked at draw time</i>"]

  hl --> anchor{"Anchor each Location"}
  anchor -->|"page + box"| geo["<b>Geometry-anchored</b><br/>box × page W,H ± padding"]
  anchor -->|"html · text · quote · note"| txt["<b>Text-anchored</b><br/>DOM Range → one rect per line<br/>quote: exact, then approximate"]
  anchor -->|"doesn't fit the source"| un(["<b>Unresolved</b><br/>+ reason, never guessed"])

  geo & txt --> paint{"Paint"}
  paint -->|".save() · .show() · CLI"| static["<b>Static form</b> · render()<br/>PDF: pypdfium2 · image: Pillow<br/>HTML / text / md: Playwright Chromium running the JS module"]
  paint -->|"highlight(container, …)"| live["<b>Live form</b> · js/source-highlighter.js<br/>PDF.js · img · sandboxed iframe · pre<br/>CSS Custom Highlight API · SVG mask veil"]

  static --> files(["PNG · vector-marked PDF · HTML page"])
  live --> viewers["<b>viewer/</b><br/>open.html · Lens · Peek"]
  check["<b>source-highlighter check</b><br/>live · deviated · dead"] -.->|statuses.json| viewers
  viewers --> apps[["robotparts.dev · blackbox_agent<br/>datasheet-extractor's source pane"]]
```
<!-- --8<-- [end:diagram] -->

Solid arrows carry data; dotted ones are a neighbour that feeds or reads it. The static and live forms share one
[geometry rule](geometry.md), and the tests measure that they draw the same rectangles.

## The parts

| Part | Job | Code |
|---|---|---|
| `Source` + the eight selectors | the source and the names of places in it; re-exported from source_capture | `source_capture` (PEP 0001) |
| `highlight()` / `Highlighted` | source + locations + style as one frozen value; `.highlight()` adds a layer, the style is picked at draw time | `src/source_highlighter/api.py`, `highlighted.py` |
| Geometry | styles and defaults, page/box → rectangle, the spotlight/blackout complement, `Mark` / `Unresolved` | `src/source_highlighter/geometry.py` |
| Static renderer | sniffs the source kind and routes it; reports what it can't place | `src/source_highlighter/render.py` |
| PDF | page rendering and vector marks in the output PDF (pypdfium2) | `src/source_highlighter/pdf.py` |
| Paint | burns marks into page images with predictable pixels (Pillow) | `src/source_highlighter/paint.py` |
| Browser | lays out HTML / text / markdown in headless Chromium running the JS module, so both forms agree | `src/source_highlighter/browser.py` |
| Live module | the interactive form: renders the source and draws marks over it, `focus()`, click events | `js/source-highlighter.js`, `js/source-msgs.js` |
| Viewers | `open.html` (one source at a Location from a URL), Lens (one reference full page), Peek (citations in any page) | `viewer/` |
| View server | serves Lens and Peek for a reference set on 127.0.0.1 | `src/source_highlighter/view.py` |
| Check | is each cited source still what was cited? polite fetch, live links (Text Fragments, `#page=&search=`) | `src/source_highlighter/check.py`, `fetch.py`, `refs.py` |
| CLI | `source-highlighter` render · `check` · `view` · `state` | `src/source_highlighter/cli.py` |
