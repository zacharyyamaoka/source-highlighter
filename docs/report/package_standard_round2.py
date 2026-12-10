"""Round 2 of the package-standard report (Zach, 2026-12-10: "lets do #2 … we kinda need 4 anyways"):
5 proposals each for the package's organization, the README's layout and the docs site's layout.
Rendered by package_template_proposals.py; exemplar screenshots come from --media/ex/*.jpg."""

from __future__ import annotations

import base64
import html
from pathlib import Path

# WHY real screenshots of real projects, not mocks (Zach: "be visual or it doesn't land"): each layout is shown as a
# project that already ships it, so the pick is made on the real look.

ORGANIZATION = [
    {
        "name": "Scientific Python cookie, as is",
        "pitch": "Take scientific-python/cookie unchanged and add only one file, package.toml. Pull template changes with `copier update`.",
        "tree": """my_pkg/
├─ src/my_pkg/
├─ tests/
├─ docs/              ← the cookie's docs layout
├─ noxfile.py
├─ pyproject.toml
├─ package.toml       ← the only addition
└─ README.md""",
        "good": "The most stock option. Hundreds of projects already have this shape, and the template keeps updating.",
        "bad": "docs/ is shaped by the generator, not by Diátaxis. No home for CONTRACT, PEPs, reports or examples.",
    },
    {
        "name": "Diátaxis folders",
        "pitch": "The cookie's skeleton, with docs/ split into the four kinds of docs. examples/ feeds both the tutorial and the gallery. Reports and their builders move out of docs/.",
        "tree": """my_pkg/
├─ src/my_pkg/
├─ tests/                 (tests/acceptance = the ruler)
├─ examples/NN_name.py    → tutorial ladder + gallery
├─ docs/
│  ├─ index.md            ← home: contract, hero, install
│  ├─ tutorial/           (generated from examples/)
│  ├─ how-to/
│  ├─ reference/          (generated from docstrings)
│  └─ explanation/        CONTRACT.md · peps/ · design.md
├─ reports/               builders + output, never in docs/
├─ package.toml           scope · built_on · links
├─ docs/conf.py           (5 lines: imports the shared config package)
├─ pyproject.toml · README.md · LICENSE""",
        "good": "The folders match the site's tabs one for one, so docs/ stops being a junk drawer.",
        "bad": "CONTRACT.md moves out of the root, and agents and links that expect it there need updating.",
    },
    {
        "name": "Everything else is declared",
        "pitch": "You write only package.toml, examples/ and explanation/. The template generates the README, the docs nav, the home page, CI and the GitHub About column from them.",
        "tree": """my_pkg/
├─ src/my_pkg/ · tests/
├─ examples/NN_name.py      (hand-written)
├─ docs/explanation/        (hand-written)
├─ package.toml             (hand-written: identity, scope, built_on)
├─ README.md                GENERATED
├─ docs/index.md            GENERATED
├─ docs/conf.py             GENERATED
└─ .github/workflows/docs.yml  GENERATED""",
        "good": "The strongest sameness: a repo can't drift, because the drifting parts aren't hand-written.",
        "bad": "The most custom tooling. Editing the README means editing package.toml, which is less natural on GitHub.",
    },
    {
        "name": "Contract at the root",
        "pitch": "Your current habit, made standard. The root holds the files people open first: README.md, CONTRACT.md and CHANGELOG.md. The docs site pulls CONTRACT.md in as an explanation page.",
        "tree": """my_pkg/
├─ README.md · CONTRACT.md · CHANGELOG.md · LICENSE
├─ package.toml
├─ src/my_pkg/ · tests/ · examples/
├─ docs/              site source only (index, how-to, peps/)
├─ reports/
└─ docs/conf.py""",
        "good": "Matches source-highlighter, pidtuna and datasheet-extractor today, so the least churn.",
        "bad": "Two homes for explanation (root and docs/). The site needs an include to show CONTRACT.",
    },
    {
        "name": "Multi-language package",
        "pitch": "For packages that ship Python and JS (source-highlighter, data-ui): one repo, one docs site, one folder per language, each with its own manifest. Reference gets a tab per language.",
        "tree": """my_pkg/
├─ python/  (pyproject.toml, src/, tests/)
├─ js/      (package.json, src/, tests/)
├─ packages/<sub>/   (stdlib-only types, e.g. source_msgs)
├─ examples/ · docs/ (Diátaxis) · reports/
├─ package.toml
└─ README.md""",
        "good": "Handles the hardest case you already have. The Python-only shape is just this minus js/.",
        "bad": "Python-only repos get a needless python/ level, unless it's optional.",
    },
]

README = [
    {
        "name": "Standard Readme, strict", "shot": "readme-standard", "who": "RichardLitt/standard-readme",
        "order": ["Title", "Banner", "Badges", "Short description", "Long description", "Table of contents", "Install", "Usage", "API", "Contributing", "License"],
        "good": "Has a published spec, so a linter can check it.", "bad": "Long and text-heavy. The picture comes late or never.",
    },
    {
        "name": "Pointer to the docs", "shot": "readme-fastapi", "who": "FastAPI, Pydantic",
        "order": ["Logo + tagline", "Badges", "Docs · Source links", "Key features (bullets)", "Install", "Minimal example", "→ Docs for everything else", "License"],
        "good": "Short, and the docs site holds the depth, so the two don't drift.", "bad": "The README alone shows little; it relies on a click.",
    },
    {
        "name": "Show, then install", "shot": "readme-httpx", "who": "HTTPX",
        "order": ["Logo + one sentence", "Badges", "Install", "A REPL session with real output", "Screenshots", "Features", "Docs link", "License"],
        "good": "Proof within one screen.", "bad": "The feature list after the screenshots repeats the docs.",
    },
    {
        "name": "Feature tour", "shot": "readme-rich", "who": "Rich",
        "order": ["Badges", "Composite image of all features", "Compatibility", "Install", "One section per feature: code + screenshot", "License"],
        "good": "The best \"can it do this?\" answer you'll find in a README.", "bad": "Very long. Duplicates the gallery once a docs site exists.",
    },
    {
        "name": "Contract + graph (yours)", "shot": None, "who": "your three sections on Pointer to the docs",
        "order": ["Title + contract line (X in → Y out)", "Hero image (from the gallery)", "▶ Docs · Source · Gallery", "Install", "3-line example + its output",
                  "Scope: in / out (and where to look)", "Built on (stock parts)", "Used by (generated)", "Docs: Tutorial · How-to · Reference · Explanation", "License"],
        "good": "Short like FastAPI's, plus scope and the dependency graph. Every heading is fixed, so a test can hold it.", "bad": "No exemplar ships exactly this. It's new, though made of stock parts.",
    },
]

DOCS = [
    {
        "name": "Zensical, top tabs per Diátaxis kind", "shot": "docs-pydantic", "who": "Pydantic (Material); Zensical's own docs",
        "layout": "Top tabs: Home · Tutorial · How-to · Reference · Explanation · Gallery. Left sidebar shows the open tab's pages. Right side: on-this-page table of contents.",
        "good": "Diátaxis shows in the chrome itself. Material's design that Python users know. mkdocstrings for reference.",
        "bad": "Zensical is 0.1.6 (beta). It doesn't run MkDocs plugins, so there's no gallery, and mkdocstrings is still \"preliminary\". Revisit once its plugin API ships.",
    },
    {
        "name": "pydata-sphinx-theme, landing cards", "shot": "docs-pydata", "who": "NumPy, pandas, SciPy, Matplotlib",
        "layout": "Top navbar of sections. The home is a grid of cards (Getting started · User guide · API · Gallery). Sidebars are per section.",
        "good": "The scientific-Python look, and the most mature parts: Sphinx, sphinx-gallery and autodoc, all battle-tested.",
        "bad": "Sphinx + MyST is heavier to configure. A markdown-only repo has to accept reStructuredText-isms.",
    },
    {
        "name": "Furo, one sidebar", "shot": "docs-furo", "who": "pip, attrs, urllib3, Black",
        "layout": "One left sidebar holding the whole tree, grouped by the four kinds as captions. No top tabs. Very calm.",
        "good": "The simplest to keep the same everywhere. Fits small packages with fewer than 20 pages.",
        "bad": "Less room for a landing hero and gallery. Sphinx, as with pydata-sphinx-theme.",
    },
    {
        "name": "Starlight, splash home", "shot": "docs-starlight", "who": "Astro, Biome, many JS tools",
        "layout": "A full-width splash home (hero, tagline, 2 action buttons, feature cards), then a sidebar with groups per kind of doc.",
        "good": "The best landing page of the five, with dark mode and search built in.",
        "bad": "Node/Astro for Python packages, and no good Python API reference generator.",
    },
    {
        "name": "pydata-sphinx-theme, gallery-led home", "shot": "docs-sklearn-gallery", "who": "scikit-learn (pydata theme + sphinx-gallery)",
        "layout": "The chrome of the second option (top navbar: Tutorial · How-to · Reference · Explanation · Gallery), but the home leads with the contract line, install and the gallery grid, easiest example first. The tutorial walks the same examples/ in order.",
        "good": "Answers \"can it do what I need?\" fastest, on the most mature stack. sphinx-gallery runs every example on each build, so the gallery can't go stale.",
        "bad": "A text-only package gets a weak first screen. It falls back to the cards home of the second option.",
    },
]


def _shot(media: Path, name: str | None, alt: str) -> str:
    if not name:
        return "<div class='mockshot'>no exemplar ships it — see the order</div>"
    path = media / "ex" / f"{name}.jpg"
    data = base64.b64encode(path.read_bytes()).decode()
    return f"<img loading='lazy' src='data:image/jpeg;base64,{data}' alt='{html.escape(alt)}'>"


def _pros(item: dict) -> str:
    return f"<p class='meta'><b>+</b> {html.escape(item['good'])}<br><b>−</b> {html.escape(item['bad'])}</p>"


def render(media: Path, verdict: str, generator_note: str) -> str:
    org = "".join(
        f"""<article class="prop"><h3><span class="num">A{i}</span>{html.escape(item['name'])}</h3><p>{html.escape(item['pitch'])}</p>
<pre class="tree">{html.escape(item['tree'])}</pre>{_pros(item)}</article>""" for i, item in enumerate(ORGANIZATION, 1))
    readme = "".join(
        f"""<article class="prop"><h3><span class="num">B{i}</span>{html.escape(item['name'])} <span class="score">{html.escape(item['who'])}</span></h3>
<div class="two"><div class="shot tall">{_shot(media, item['shot'], item['who'] + ' README')}</div>
<div><h4>Sections, top to bottom</h4><ol>{''.join(f'<li>{html.escape(s)}</li>' for s in item['order'])}</ol>{_pros(item)}</div></div></article>"""
        for i, item in enumerate(README, 1))
    docs = "".join(
        f"""<article class="prop"><h3><span class="num">C{i}</span>{html.escape(item['name'])} <span class="score">{html.escape(item['who'])}</span></h3>
<div class="two"><div class="shot">{_shot(media, item['shot'], item['who'] + ' docs')}</div>
<div><h4>Layout</h4><p>{html.escape(item['layout'])}</p>{_pros(item)}</div></div></article>"""
        for i, item in enumerate(DOCS, 1))
    return f"""
<h2 id="round2">Round 2 (2026-12-10): #2's docs site + #4's template: organization, README, docs site</h2>
<div class="verdict">{verdict}</div>
<h3 class="set">Generator note</h3>{generator_note}
<h3 class="set" id="org">A · Package organization: 5 proposals</h3>{org}
<h3 class="set" id="readme">B · README layout: 5 proposals (real READMEs, top 1500 px)</h3>{readme}
<h3 class="set" id="docs">C · Docs site layout: 5 proposals (real sites, first screen)</h3>{docs}
"""


CSS = """
.tree { background:var(--soft); border:1px solid var(--line); border-radius:8px; padding:10px 12px; font:12.5px/1.5 ui-monospace,monospace; overflow-x:auto; margin:8px 0 0; }
.shot img { width:100%; height:auto; border:1px solid var(--line); border-radius:6px; display:block; }
.shot.tall { max-height:560px; overflow:auto; border-radius:6px; }
.mockshot { border:1px dashed var(--muted); border-radius:6px; padding:40px 12px; text-align:center; color:var(--muted); }
h3.set { margin:36px 0 4px; font-size:22px; }
code, a { overflow-wrap:anywhere; }
"""
