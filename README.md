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

## API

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

## Release gate

Every promise above is one test in [`tests/test_api.py`](tests/test_api.py) (21 tests), on real fixtures, no internet,
headless only. Full suite: **281 passed** (twice, 2026-12-10, tag `v0.2`).

| Promise | Test (`tests/test_api.py::…`) |
|---|---|
| `highlight()` takes a Source, path or URL (link only) | `test_highlight_turns_a_source_a_path_or_a_url_into_a_highlighted` |
| `highlight(highlighted, more)` accumulates, immutable | `test_highlight_accumulates_onto_a_highlighted_and_leaves_it_unchanged` |
| chained methods = the function | `test_chained_methods_are_the_function` |
| selector = compact string = §2 dict | `test_a_selector_its_compact_string_and_its_dict_draw_the_same_marks` |
| `Source` + selectors re-exported | `test_source_and_the_eight_selectors_are_source_captures` |
| style chosen at `.save()`, value unchanged | `test_style_is_chosen_at_save_and_the_value_is_unchanged` |
| the five styles each draw | `test_the_five_styles_each_draw_a_distinct_picture` |
| PDF → PNG per page / vector PDF | `test_pdf_saves_a_png_per_marked_page_or_a_vector_marked_pdf` |
| image → same-size image | `test_an_image_saves_as_an_image_of_the_same_size` |
| HTML → PNG via headless Chromium | `test_an_html_page_saves_as_a_png_laid_out_by_headless_chromium` |
| text → self-contained `.html` | `test_text_saves_as_a_self_contained_html_page` |
| unplaceable → `unresolved` with why | `test_what_cannot_be_placed_is_reported_with_why_never_guessed` |
| `.show()` writes a page, opens nothing headless | `test_show_writes_a_page_and_opens_nothing_when_headless` |
| `render()` from §2 dicts / JSON / Source | `test_render_draws_a_file_from_contract_locations` |
| CLI draw | `test_cli_draws_and_prints_outputs_marks_and_unresolved` |
| CLI `check` | `test_cli_check_writes_a_status_per_reference` |
| CLI `view` | `test_cli_view_serves_lens_on_localhost_and_opens_no_browser` |
| CLI `state` | `test_cli_state_writes_sizes_and_statuses_with_no_machine_paths` |
| ES module `highlight()` | `test_es_module_highlight_draws_marks_and_reports_unresolved` |
| `scripts/vendor.py` | `test_vendor_copies_the_viewers_pinned_by_sha256` |
| `open.html?src=&where=` | `test_open_html_marks_the_cited_place_from_a_plain_url` |

Rerun (needs `pnpm --dir js install` and `playwright install chromium` once):

```bash
uv run --directory /home/bam/source-highlighter pytest -q
```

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
