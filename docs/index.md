# source-highlighter

<!-- WHY a hero (Zach, 2026-12-10: "a hero video/image/diagram on each home page that really at a glance tells you what
you want to see"). This one is recorded from the real module (scripts/build_site.py, showcase/media/); the system diagram
is on explanation/system.md. -->
<figure class="hero" markdown>
<video autoplay muted loop playsinline controls preload="auto" poster="assets/hero-poster.jpg">
  <source src="assets/hero.webm" type="video/webm">
  <source src="assets/hero.mp4" type="video/mp4">
</video>
<figcaption>Recorded from the real module: four cells of a motor spec table (GIM4305-10) marked as highlight, box, spotlight and blackout, with the Python call on screen.</figcaption>
</figure>

--8<-- "README.md:overview"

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

!!! tip "See it running"
    The **[showcase](/source-highlighter/showcase/)** is the hand-built landing page: the standard viewers and a gallery drawing live in
    your browser, and the API with its real output.

## Install

```bash
pip install "source-highlighter @ git+https://github.com/zacharyyamaoka/source-highlighter"
playwright install chromium        # HTML and text sources are laid out by headless Chromium
```

From a checkout: `uv sync && pnpm --dir js install`. The ES module and the viewers are files, not a package to
install: [vendor them](https://zacharyyamaoka.github.io/source-highlighter/how-to/standard-viewers/) into your app.

## Quick start

--8<-- "README.md:quickstart"

## Scope

--8<-- "docs/explanation/scope.md:scope"

## Built on

--8<-- "README.md:built-on"

## Used by

--8<-- "README.md:used-by"

## Where to go next

| | |
|---|---|
| [Showcase](/source-highlighter/showcase/) | the landing page: viewers and gallery running live, the API, the CI tests |
| [Tutorial](/source-highlighter/tutorial/) | learn it by doing, simple → complex (the gallery, in order) |
| [How-to](/source-highlighter/how-to/) | recipes for one goal each: drop in the viewers, use it from Python / CLI / JS, open a source at a Location, check or view a reference set, run the demo |
| [Reference](/source-highlighter/reference/) | the API, generated from the code, and the CLI |
| [Explanation](/source-highlighter/explanation/) | why: the [contract](/source-highlighter/explanation/contract/), the `Source` API, the geometry rule, how the tests measure, the [decisions](/source-highlighter/peps/) |
