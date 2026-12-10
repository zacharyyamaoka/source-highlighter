# source-highlighter

<!-- WHY this README is light (Zach, 2026-12-10, package standard): it is the repo's map of content — what it is, how
to start, where everything else lives. Its links go to the published docs pages, so they work on GitHub and on the
docs home alike. The depth lives in docs/; the docs home includes the marked sections below verbatim
(pymdownx.snippets), so they are written once. Headings are the package standard: keep them. -->

<!-- --8<-- [start:overview] -->
**Source + locations + style in → the source, highlighted, out.**

Five styles: `highlight` (yellow highlighter), `box` (circling words), `underline`, `spotlight` (everything else
dimmed), `blackout` (blackout poetry). Two forms: static (a PNG, a vector-marked PDF or an HTML page, from Python or
the CLI) and live (an ES module that draws over the source in a page).

| Source | Static (Python / CLI) | Interactive (ES module) |
|---|---|---|
| PDF | PNG per marked page, or a vector-marked PDF (pypdfium2) | PDF.js canvas + overlay |
| Image | image of the same size (Pillow) | `<img>` + overlay |
| HTML | PNG of the page laid out by headless Chromium, or of its visual twin (`--twin`) | sandboxed `<iframe srcdoc>`; CSS Custom Highlight API |
| Text / markdown | raw: PNG or a self-contained `.html`; rendered (`--markdown rendered`): PNG of the note as Obsidian draws it | raw: `<pre>`; rendered (`{kind: "markdown"}`): Zach's like-obsidian viewer |

<!-- WHY (Zach, 2026-12-10): "we had the gallery, but I thought the standard viewers were out of scope, when they were
not!" The viewers ship, are tested and are meant to be dropped into other sites: say so first. -->
**The standard viewers ship with it** — you don't have to build one: `open.html` (one source opened at the cited
value, from a plain link), **Lens** (a reference set, one reference per page), **Peek** (hover a value in any page for
a crop of its source), the ES module and `.show()`. Drop them into any site with one command, shadcn-style:
[Drop in the standard viewers](https://zacharyyamaoka.github.io/source-highlighter/how-to/standard-viewers/).

▶ **[Showcase](https://zacharyyamaoka.github.io/source-highlighter/showcase/)** — the viewers and a gallery running live, the API with its real output, and the CI tests of the deployed commit.

📖 **[Docs](https://zacharyyamaoka.github.io/source-highlighter/)** · [Gallery](https://zacharyyamaoka.github.io/source-highlighter/gallery/) · [Contract](https://zacharyyamaoka.github.io/source-highlighter/explanation/contract/) · [Decisions](https://zacharyyamaoka.github.io/source-highlighter/peps/)
<!-- --8<-- [end:overview] -->

## Install

<!-- --8<-- [start:install] -->
```bash
pip install "source-highlighter @ git+https://github.com/zacharyyamaoka/source-highlighter"
playwright install chromium        # HTML and text sources are laid out by headless Chromium
```

From a checkout: `uv sync && pnpm --dir js install`. The ES module and the viewers are files, not a package to
install: [vendor them](https://zacharyyamaoka.github.io/source-highlighter/how-to/standard-viewers/) into your app.
<!-- --8<-- [end:install] -->

## Quick start

<!-- --8<-- [start:quickstart] -->
```python
from source_highlighter import Source, PageBox

src = Source.from_file("tests/fixtures/j60-joint.pdf")
marked = src.highlight("page=2&xywh=percent:19.2,30.9,6.4,0.8").highlight(PageBox(2, 0.19, 0.31, 0.07, 0.01))
result = marked.save("out/j60-box.png", "box")       # the style is picked when you draw; marked.show() opens it
print(result.outputs, len(result.marks), "marks")
```
<!-- --8<-- [end:quickstart] -->

## Scope

<!-- --8<-- [start:scope] -->
**In scope:**

- **The standard viewers** (`open.html`, Lens, Peek), the ES module and `.show()`, ready to drop into any site,
  shadcn-style via `scripts/vendor.py`.
- Anchoring a Location on a source: exactly those characters or that box, or a refusal that says why.
- Painting it in one of the five styles.
- Two output forms: static (PNG / marked PDF / HTML page) and live (the ES module).

**Out of scope, and where to look instead:**

- **Deciding *what* to mark.** The caller does that: [datasheet-extractor](https://github.com/zacharyyamaoka/datasheet-extractor) or [markdownify](https://github.com/zacharyyamaoka/markdownify).
- **Capturing and storing sources.** Use `markdownify capture`; `Source.capture()` only calls it.
- **A full document-management *app*** around the viewers: a library of sources, search across them, editing. The
  viewers ship here; the app that lists and manages sources is yours, built around them the way
  [robotparts.dev](https://robotparts.dev)'s datasheet pages and the blackbox_agent dashboard's Sources do.
- **Turning "this value" into a Location.** That is the describing step below this package (contract §2).
- **The `Source` type and the selectors.** They live in [source_capture](https://github.com/zacharyyamaoka/source_capture) ("Raw in, Source out", PEP 0001), re-exported here; `Highlighted` and `highlight()` are this package's ("Source in, Highlighted out").
<!-- --8<-- [end:scope] -->

## Docs

<!-- --8<-- [start:docs-map] -->
| | |
|---|---|
| [Showcase](https://zacharyyamaoka.github.io/source-highlighter/showcase/) | the landing page: viewers and gallery running live, the API, the CI tests |
| [Tutorial](https://zacharyyamaoka.github.io/source-highlighter/tutorial/) | learn it by doing, simple → complex (the gallery, in order) |
| [How-to](https://zacharyyamaoka.github.io/source-highlighter/how-to/) | recipes for one goal each: drop in the viewers, use it from Python / CLI / JS, open a source at a Location, check or view a reference set, run the demo |
| [Reference](https://zacharyyamaoka.github.io/source-highlighter/reference/) | the API, generated from the code, and the CLI |
| [Explanation](https://zacharyyamaoka.github.io/source-highlighter/explanation/) | why: the [contract](https://zacharyyamaoka.github.io/source-highlighter/explanation/contract/), the `Source` API, the geometry rule, how the tests measure, the [decisions](https://zacharyyamaoka.github.io/source-highlighter/peps/) |
<!-- --8<-- [end:docs-map] -->

## Decisions

One record per real decision, in [`docs/peps/`](docs/peps/) (newest first; all of them on the
[docs site](https://zacharyyamaoka.github.io/source-highlighter/peps/)).

<!-- package-graph:decisions — generated from docs/peps frontmatter by tools/package_graph.py -->
- [0002 · Decisions are one markdown file each in docs/peps, with Bases frontmatter](docs/peps/0002-decisions-are-one-markdown-file-each-in-docs.md) — accepted, 2026-12-10
- [0001 · The `Source` type: one thing every source app passes around](docs/peps/0001-the-source-type.md) — accepted, 2026-11-16
<!-- /package-graph:decisions -->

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

**Built here, because no stock part does it:** the five styles as one measured rule across both forms; refusing an
ambiguous anchor instead of guessing; `open.html`, Lens and Peek. PyMuPDF (AGPL) is deliberately not used.
rough-notation (MIT) would give box/underline a hand-drawn look; v0 draws plain rectangles so the two forms can be
measured against each other.
<!-- --8<-- [end:built-on] -->

## Used by

<!-- --8<-- [start:used-by] -->
<!-- package-graph:used-by — generated from the other packages' built_on by tools/package_graph.py; never hand-edit -->
_No package under the scanned roots lists this one in its `built_on` yet._
<!-- /package-graph:used-by -->

Not yet on the package standard (no `package.toml`), so listed by hand until they are:

| Project | Uses it for |
|---|---|
| [datasheet-extractor](https://github.com/zacharyyamaoka/datasheet-extractor) | writes every extracted value's `where` with source_capture's selectors (the ones this package draws) |
| [robotparts.dev](https://robotparts.dev) | "See it in the source": opens a datasheet at the cited value |
| [blackbox_agent](https://github.com/zacharyyamaoka/blackbox_agent) dashboards | the Sources panel, which vendors `open.html` to open each reference at its spot |
| [markdownify](https://github.com/zacharyyamaoka/markdownify) | its round-trip reports; its truth is this package's test oracle |
| Clank's Markdownify view | the source pane next to the markdown |
<!-- --8<-- [end:used-by] -->

## License

MIT
