"""Round 3 of the package-standard report (Zach, 2026-12-10): the picks, built as github.com/zacharyyamaoka/package_template
and proved on two generated packages. Screenshots come from --media/ex3/*.jpg (the generated sites, served locally)."""

from __future__ import annotations

import base64
import html
from pathlib import Path

TREE = """my-package/
├─ README.md            the map: overview · install · quick start · scope · docs · decisions · built on · used by
├─ package.toml         facts about itself: name, one_line, links, [[built_on]]
├─ AGENTS.md            the standard + the generated "Record decisions" block
├─ mkdocs.yml           Material; tabs = Home · Tutorial · Gallery · How-to · Reference · Explanation
├─ docs/
│  ├─ index.md          includes the README's marked sections (written once)
│  ├─ tutorial/  how-to/  reference/ (from docstrings)
│  ├─ explanation/      contract.md · graph.md (Built on · Used by)
│  └─ peps/             NNNN-slug.md decision records (0001 shipped) → Decisions page, newest first
├─ python/              the readable source of truth
│  ├─ src/<module>/  tests/  examples/plot_NN_*.py  (→ the gallery, run every build)
│  └─ pyproject.toml    dev + docs groups; .python-version 3.13
├─ js/   cpp/           later ports, only when asked for (copier `languages`)
├─ tools/package_graph.py   writes/checks Built on + Used by
├─ reports/             work reports, never in docs/
└─ .github/workflows/docs.yml   graph check → tests → mkdocs build --strict → Pages"""


def _img(media: Path, name: str, alt: str, caption: str) -> str:
    data = base64.b64encode((media / "ex3" / f"{name}.jpg").read_bytes()).decode()
    return f"<figure class='wide'><img loading='lazy' src='data:image/jpeg;base64,{data}' alt='{alt}'><figcaption>{caption}</figcaption></figure>"


def render(media: Path) -> str:
    shots = "".join([
        _img(media, "home", "Generated docs home", "Docs home: the README's overview, install, quick start and scope, included rather than copied."),
        _img(media, "graph-a", "demo-a Used by demo-b", "demo-a's <b>Used by</b>, generated from demo-b's <code>built_on</code>. Nobody wrote this row by hand."),
        _img(media, "example", "Gallery example", "Gallery: <code>python/examples/plot_01_basics.py</code>, run during the build, with its real output."),
        _img(media, "reference", "API reference", "Reference, generated from the docstring (mkdocstrings)."),
        _img(media, "dark", "Dark mode", "The same home page in dark mode, which follows the system setting."),
    ])
    return f"""
<h2 id="round3">Round 3 (2026-12-10): built — <code>package_template</code></h2>
<div class="verdict"><b>Your picks are a working copier template</b> at
<a href="https://github.com/zacharyyamaoka/package_template">github.com/zacharyyamaoka/package_template</a> (private).
One command makes a new package. <code>copier update</code> later pulls template changes into every package and keeps each package's own edits.
<br><code>uvx copier copy --trust gh:zacharyyamaoka/package_template ~/my-package</code></div>
<ul>
<li><b>Organization:</b> A2 Diátaxis folders. Each language is a folder at the top (<code>python/</code> first), like mjbots/moteus but without its <code>lib/</code> level. Python is the readable source; <code>js/</code> and <code>cpp/</code> are later ports.</li>
<li><b>README:</b> B2 plus your headings. It's a light map: overview, install, quick start, scope, a table pointing into the docs, built on, used by.
  <ul><li>The docs home includes those sections verbatim (pymdownx.snippets), so each is written once.</li>
  <li>The README's links go to the published docs pages, so they work on GitHub and on the docs home alike.</li></ul></li>
<li><b>Docs:</b> MkDocs Material, pinned to MkDocs 1.x.
  <ul><li>Tabs: Home · Tutorial · Gallery · How-to · Reference · Explanation.</li>
  <li>Plugins: mkdocs-gallery and mkdocstrings.</li>
  <li>Move to Zensical, which reads <code>mkdocs.yml</code>, once it's out of beta and runs plugins.</li></ul></li>
<li><b>Decisions</b> (the package decisions standard, folded in on 2026-12-10): records live in <code>docs/peps/</code>, each with Bases frontmatter. The Decisions page lists them newest first, with superseded ones struck through. The README shows the 3 newest, and <code>AGENTS.md</code> gets its block from <code>decisions.py agents</code>.</li>
<li><b>Graph:</b> <code>package.toml</code> lists only this package's own <code>[[built_on]]</code>. <code>tools/package_graph.py --write --roots ~</code> generates both tables, and <code>--check</code> runs in CI.</li>
</ul>
<pre class="tree">{html.escape(TREE)}</pre>
<h3 class="set">The generated site (demo packages, served locally)</h3>
<div class="shots">{shots}</div>
<h3 class="set">Proved</h3>
<ul>
<li><b><code>tests/test_template.py</code>: 2 passed.</b>
  <ul><li>It renders two packages, one with Python and JS and one with Python only, where the second is built on the first.</li>
  <li>For each: its tests pass, the graph check passes and <code>mkdocs build --strict</code> passes, with no dead links.</li>
  <li>The first package's Used by lists the second.</li>
  <li>The graph check is shown to go red when <code>built_on</code> drifts from the README.</li></ul></li>
<li><b><code>copier update</code></b> pulled a template change (Pillow) into two existing packages and kept their own <code>built_on</code> edits.</li>
<li><b>Rendering from GitHub</b> (<code>gh:zacharyyamaoka/package_template</code>) works. The answers file records the template commit.</li>
<li><b>Not yet run:</b> the generated GitHub Actions workflow. No package has been pushed with it.</li>
</ul>
<h3 class="set">Stock-part snags found and pinned (each has a WHY in the template)</h3>
<ul>
<li><b>mkdocs-gallery 0.10.4</b>, its latest release (2024), has two bugs:
  <ul><li>It crashes on Python 3.14, which removed <code>ast.Str</code>. The Python lane is pinned to 3.13.</li>
  <li>It zips notebooks it never wrote. <code>download_all_examples: false</code> works around it.</li></ul>
  This plugin is the weakest part of the stack. If it stays unmaintained, the fallback is a small MkDocs hook that runs <code>examples/</code>.</li>
<li><b>hatchling</b> won't use a README from outside the project folder, so <code>python/</code> has its own short README that points up to the main one.</li>
<li><b>Python-Markdown</b> needs a blank line before a list, unlike GitHub. The template is written for both.</li>
</ul>
"""
