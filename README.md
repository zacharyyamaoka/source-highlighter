# source-highlighter

<!-- WHY a card (Zach, 2026-12-11: "really slim it down... most of the stuff should be in the documentation"; picked
proposal "A · Card"): the README is the cover page — hero, what it is, quick start, built on, used by. Everything else
(scope, docs map, decisions) lives in docs/. The hero is the first gallery example's first figure,
copied to docs/assets/hero.png on every docs build (tools/mkdocs_hooks/hero.py). The docs home includes the marked
sections verbatim (pymdownx.snippets), so they are written once. Headings are the package standard: keep them. -->

![source-highlighter: the first gallery example's result](docs/assets/hero.png)

<!-- --8<-- [start:overview] -->
**Source + locations + style in → the source, highlighted, out.**

📖 **[Docs](https://zacharyyamaoka.github.io/source-highlighter/)** · [Gallery](https://zacharyyamaoka.github.io/source-highlighter/gallery/) · [API](https://zacharyyamaoka.github.io/source-highlighter/reference/) · [Decisions](https://zacharyyamaoka.github.io/source-highlighter/peps/)
<!-- --8<-- [end:overview] -->

## Quick start

<!-- --8<-- [start:quickstart] -->
```bash
pip install "source-highlighter @ git+https://github.com/zacharyyamaoka/source-highlighter"
playwright install chromium        # HTML and text sources are laid out by headless Chromium
```

```python
from source_highlighter import Source, PageBox

src = Source.from_file("tests/fixtures/j60-joint.pdf")
marked = src.highlight("page=2&xywh=percent:19.2,30.9,6.4,0.8").highlight(PageBox(2, 0.19, 0.31, 0.07, 0.01))
result = marked.save("out/j60-box.png", "box")       # the style is picked when you draw; marked.show() opens it
print(result.outputs, len(result.marks), "marks")
```
<!-- --8<-- [end:quickstart] -->

## Built on

<!-- --8<-- [start:built-on] -->
<!-- package-graph:built-on — generated from package.toml by tools/package_graph.py; edit package.toml -->
| Part | Kind | Used for |
|---|---|---|
| [source_capture](https://github.com/zacharyyamaoka/source_capture) | ours | the `Source` type and the eight selectors (PEP 0001; formerly source_msgs), re-exported |
| [pypdfium2 (PDFium)](https://github.com/pypdfium2-team/pypdfium2) | stock | PDF page rendering; vector marks in the PDF output (Apache-2.0 / BSD-3-Clause) |
| [Pillow](https://python-pillow.org/) | stock | compositing marks into page images and images (MIT-CMU) |
| [Playwright + Chromium](https://playwright.dev/python/) | stock | laying out HTML and text for the static PNG (Apache-2.0; Chromium BSD-3-Clause) |
| [PDF.js (pdfjs-dist)](https://mozilla.github.io/pdf.js/) | stock | PDF rendering in the browser (Apache-2.0) |
| [CSS Custom Highlight API](https://developer.mozilla.org/en-US/docs/Web/API/CSS_Custom_Highlight_API) | stock | painting html/text highlight + underline without touching the DOM (web platform) |
| [SVG mask](https://developer.mozilla.org/en-US/docs/Web/SVG/Element/mask) | stock | the spotlight / blackout veil with location-shaped holes (web platform) |
| [iframe sandbox srcdoc + CSP](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/iframe#sandbox) | stock | showing an archived page offline and script-free (web platform) |
| [approx-string-match 2.0.1 (vendored)](https://github.com/robertknight/approx-string-match-js) | stock | the approximate quote find (MIT) |
| [Hypothesis matchQuote (vendored)](https://github.com/hypothesis/client/blob/main/src/annotator/anchoring/match-quote.ts) | stock | scoring approximate quote matches, wrapped so ambiguity is reported (BSD-2-Clause) |
| [like_obsidian_md_viewer](https://github.com/zacharyyamaoka/like_obsidian_md_viewer) | ours | rendered markdown, built and vendored (Zach's fork of atomic-editor, CodeMirror 6; MIT) |
| [Text Fragments](https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Fragment/Text_fragments) | stock | the live link: the browser highlights the quote itself (web platform) |
| [PDF open parameters](https://www.rfc-editor.org/rfc/rfc8118.html) | stock | the live link to a PDF: `#page=N&search=` (+ pdf.js `phrase=true`) |
| [numpy, pdfplumber, pytest (dev only)](https://docs.pytest.org/) | stock | pixel measurements, fixture generation, tests (BSD-3 / MIT / MIT) |
| [MkDocs Material + mkdocs-gallery + mkdocstrings (docs only)](https://squidfunk.github.io/mkdocs-material/) | stock | this docs site and its gallery |
<!-- /package-graph:built-on -->
<!-- --8<-- [end:built-on] -->

## Used by

<!-- --8<-- [start:used-by] -->
<!-- package-graph:used-by — generated from the other packages' built_on and pyproject dependencies by tools/package_graph.py; never hand-edit -->
| Part | Kind | Used for |
|---|---|---|
| [datasheet-extractor](https://zacharyyamaoka.github.io/datasheet-extractor/) | ours | drawing a read: `result.highlight()` and every gallery picture (Python, `show` extra, v0.2), and the Sources app's source pane (ES module, vendored) |
| [source-msgs](https://github.com/zacharyyamaoka/source_msgs) | ours | `show` extra |
<!-- /package-graph:used-by -->
<!-- --8<-- [end:used-by] -->

MIT
