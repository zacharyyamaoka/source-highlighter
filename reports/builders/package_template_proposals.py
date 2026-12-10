"""Build reports/package-template-proposals-2026-12-10.html: prior art for READMEs and landing pages, the
syntax-highlighting before/after on this repo's site, and 5 proposals for one standard shape for every package.

    uv run python reports/builders/package_template_proposals.py --media DIR --out /home/bam/source-highlighter/reports/media/  (inline images: gitignored)

DIR holds before-api.png (the live site before 711eca3), after-api.png and after-card.png (the rebuilt site).
"""

from __future__ import annotations

import argparse
import base64
import html
from pathlib import Path

import package_standard_round2 as round2
import package_standard_round3 as round3

CRITERIA = [
    ("glance", "Answers “can it do what I need?” in 10 seconds (hero + gallery)", 5),
    ("fresh", "Can't go stale: every example and output is run by CI", 5),
    ("shape", "Same shape in every package: zero relearning between repos", 4),
    ("stock", "Off-the-shelf parts where one fits", 4),
    ("cheap", "Cheap per package: one command, a few files to fill", 3),
    ("ladder", "Use cases climb from simple to complex", 3),
]

PROPOSALS = [
    {
        "n": 1, "name": "The README is the page",
        "pitch": "Standard Readme's section order, strictly. The landing page is the README rendered, plus a hero and a gallery strip injected at fixed slots.",
        "readme": ["Title + one-line contract", "Badges · ▶ Landing page link", "Hero image/GIF", "Install (1 line)", "Usage (3–10 lines + output)",
                    "Gallery strip (3 thumbnails)", "API (table → reference)", "Why / design (PEP links)", "Contributing · License"],
        "page": [("hero", "Title · contract · hero video"), ("code", "Install + usage, = README"), ("grid", "Gallery strip"), ("text", "README remainder")],
        "files": "README.md, examples/ (3 scripts), one shared `readme_site` builder",
        "stock": "Standard Readme spec; pdoc's “README is the index”; Pygments",
        "scores": {"glance": 3, "fresh": 4, "shape": 4, "stock": 4, "cheap": 5, "ladder": 2},
        "good": "One source of truth; GitHub and the site never disagree.", "bad": "A README can't hold a live gallery; the page stays thin.",
    },
    {
        "n": 2, "name": "Diátaxis docs site (stock generator)",
        "pitch": "A real docs site per package: Home, Tutorial (simple → complex), How-to, Reference (generated), Explanation (PEPs, CONTRACT). Gallery from mkdocs-gallery.",
        "readme": ["Title + contract", "▶ Docs link", "Hero", "Install", "3-line example", "→ Tutorial / How-to / Reference / Explanation", "License"],
        "page": [("hero", "Home: hero + install + 3 lines"), ("nav", "Sidebar: Tutorial · How-to · Reference · Explanation"), ("grid", "Gallery (mkdocs-gallery)"), ("text", "Reference (mkdocstrings)")],
        "files": "mkdocs.yml / zensical.toml, docs/, examples/plot_*.py",
        "stock": "Zensical or ProperDocs + mkdocstrings + mkdocs-gallery (Scientific Python's recommended stack)",
        "scores": {"glance": 3, "fresh": 5, "shape": 5, "stock": 5, "cheap": 2, "ladder": 5},
        "good": "All stock, search and API reference for free; the use-case ladder is the Tutorial.",
        "bad": "MkDocs Material is in maintenance (fixes promised until 2026-11-05); Zensical is early and its mkdocstrings support is preliminary. The home page is generic; your hero and live viewers fight the theme.",
    },
    {
        "n": 3, "name": "Gallery first",
        "pitch": "The page is a numbered grid of examples, easiest first. Each card is a picture of the real output, the 5–10 lines that made it, and the printed output. Same idea as the matplotlib and scikit-learn galleries.",
        "readme": ["Title + contract", "▶ Gallery link", "3 gallery thumbnails", "Install", "Example 01 inline", "→ full gallery", "License"],
        "page": [("hero", "One line + install"), ("grid", "01 Basics · 02 … · 03 … (cards)"), ("grid", "04 … · 05 … · 06 Advanced"), ("text", "API table · decisions")],
        "files": "examples/NN_name.py (docstring = title + what it shows), one builder",
        "stock": "sphinx-gallery / mkdocs-gallery file convention (examples/*.py, docstring header); Pygments",
        "scores": {"glance": 5, "fresh": 5, "shape": 4, "stock": 3, "cheap": 3, "ladder": 4},
        "good": "Fastest “can it do this?” answer; the examples are the tests of the docs.", "bad": "Explanation and the API get squeezed; packages with no visual output have weak cards.",
    },
    {
        "n": 4, "name": "A stock package template, applied like a black box",
        "pitch": "A `package_template` repo, the way blackbox_agent works now. `apply_template.py --pkg ~/x` writes the README header, the site, the Pages workflow and a shape test. `--check` names how a package differs. Each package fills in one `package.toml` (a superset of robot-sdk.toml).",
        "readme": ["Generated header: title · contract · ▶ page", "Install", "Usage", "Gallery (from examples/)", "API", "Decisions", "License"],
        "page": [("nav", "Stock bar: name · Gallery · API · GitHub"), ("hero", "Contract · hero"), ("grid", "Gallery"), ("text", "API · decisions · tests")],
        "files": "package.toml, examples/, hero media; everything else is applied",
        "stock": "Copier (template updates) or your apply_template.py; robot-sdk.toml self-declaration",
        "scores": {"glance": 4, "fresh": 4, "shape": 5, "stock": 2, "cheap": 4, "ladder": 3},
        "good": "Shape is enforced, not hoped for; hubs (robot-sdk) read package.toml.", "bad": "It's a delivery mechanism; it still needs a page shape (1, 3 or 5).",
    },
    {
        "n": 5, "name": "Contract-first one-pager (Source Highlighter, made standard)",
        "pitch": "Make today's Source Highlighter page the standard, with a fixed section order and one primary button. This fixes pidtuna's two misses: install sits below the fold, and the four hero buttons split attention.",
        "readme": ["Title", "**X in → Y out** (the contract)", "▶ Landing page", "Install", "API in 3 lines", "Use-case ladder (links)", "Scope: in / out", "Built on (stock parts table)", "Used by (generated)", "CONTRACT · PEPs", "License"],
        "page": [("hero", "1 Contract line · hero video · Install"), ("code", "2 The API in 3 lines + types table"), ("grid", "3 Use cases: simple → complex"), ("grid", "4 Live gallery, one card per input kind"), ("text", "5 Scope: in / out · 6 Built on (stock parts) · 7 Used by"), ("text", "8 Tests (CI) · 9 Decisions (PEPs)")],
        "files": "examples/NN_*.py, hero recorder, a page config",
        "stock": "Pygments at build time; your page builder becomes one shared library",
        "scores": {"glance": 5, "fresh": 5, "shape": 4, "stock": 2, "cheap": 3, "ladder": 4},
        "good": "Already proven on one package, and you said this one is “quite good”.", "bad": "Hand-built per repo until the builder is shared; no search or reference pages.",
    },
]

ROUND2_VERDICT = '''<b>The picks: A2 + B5 + C5, all on Sphinx.</b>
<ul>
<li><b>Organization (A2).</b> Diátaxis folders: <code>examples/</code> feeds both the tutorial and the gallery, and reports move out of <code>docs/</code>. The skeleton is scientific-python/cookie's, and <code>copier update</code> pushes template changes to every repo.</li>
<li><b>README (B5).</b> FastAPI's short README that points to the docs, plus your three sections: Scope, Built on, and a generated Used by.</li>
<li><b>Docs site (C5).</b> pydata-sphinx-theme with a gallery-led home, scikit-learn's shape.</li>
<li><b>What makes them all look the same:</b> one shared config package, so each repo's <code>docs/conf.py</code> is about 5 lines that import it. That one package holds the theme, the navbar order, the landing template and the Used-by extension. Change it once and every site restyles.</li>
<li><b>Why Sphinx and not Zensical</b> (the pick last round): see the generator note below. In short, Zensical can't build a gallery yet.</li>
<li><b>It still keeps the exits open.</b> Pages are MyST markdown and examples are plain <code>.py</code> files, so moving to Zensical later means a new config, not rewritten content.</li>
</ul>'''
ROUND2_NOTE = '''<ul>
<li><b>Zensical</b> is at 0.1.6 (beta), released Dec 8.
  <ul><li>It doesn't run MkDocs plugins: it ships its own fixed list and ignores anything else without warning.</li>
  <li><b>mkdocs-gallery does not work</b> on it.</li>
  <li>Its mkdocstrings support is still called "preliminary".</li>
  <li>The plugin API is "up next", with paid-tier members getting it first.</li></ul>
  <a href="https://zensical.org/compatibility/plugins/">plugins</a> · <a href="https://zensical.org/roadmap/">roadmap</a></li>
<li><b>MkDocs</b> isn't a safe base either.
  <ul><li>Material for MkDocs is in maintenance mode, at 9.8.2.</li>
  <li>MkDocs 2.0 drops plugins and is contested.</li>
  <li>ProperDocs is the 1.x fork that keeps going.</li></ul></li>
<li><b>Sphinx</b>: every piece is current.
  <ul><li>Sphinx 9.2 and pydata-sphinx-theme 0.25 (Dec 8)</li>
  <li>sphinx-gallery 0.22 and MyST 5.2</li>
  <li>sphinx-autoapi 3.9</li>
  <li><b>intersphinx</b>: cross-repo links, which turns Built on / Used by into real wiki-style links between your sites</li></ul>
  NumPy, pandas, SciPy and scikit-learn use this stack, and it's the scientific-python/cookie default. <a href="https://learn.scientific-python.org/development/guides/docs/">guide</a></li>
<li><b>Starlight</b> (Astro) makes the best landing page and now has a young Python reference generator (starlight-pydocs 0.5). It has no Python gallery. Worth revisiting only if the JS side comes to dominate.</li>
<li><b>Used by:</b> no docs plugin builds this. It's a small Sphinx extension in the shared package, reading every repo's <code>package.toml</code> <code>built_on</code> and reversing it.</li>
</ul>'''

WEIGHTS = {key: weight for key, _, weight in CRITERIA}


def total(scores: dict[str, int]) -> int:
    return sum(WEIGHTS[key] * score for key, score in scores.items())


def data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def wireframe(page: list[tuple[str, str]]) -> str:
    return "<div class='wf'>" + "".join(f"<div class='wf-{kind}'>{html.escape(label)}</div>" for kind, label in page) + "</div>"


def proposal_card(proposal: dict) -> str:
    readme = "".join(f"<li>{html.escape(item).replace('**', '')}</li>" for item in proposal["readme"])
    return f"""<article class="prop" id="p{proposal['n']}">
<h3><span class="num">{proposal['n']}</span>{html.escape(proposal['name'])} <span class="score">{total(proposal['scores'])}/120</span></h3>
<p>{html.escape(proposal['pitch'])}</p>
<div class="two"><div><h4>Landing page</h4>{wireframe(proposal['page'])}</div>
<div><h4>README, top to bottom</h4><ol>{readme}</ol></div></div>
<p class="meta"><b>Per package you write:</b> {html.escape(proposal['files'])}<br><b>Stock parts:</b> {html.escape(proposal['stock'])}</p>
<p class="meta"><b>+</b> {html.escape(proposal['good'])}<br><b>−</b> {html.escape(proposal['bad'])}</p></article>"""


def score_table() -> str:
    head = "".join(f"<th title='{html.escape(text)}'>{key}<br><small>×{weight}</small></th>" for key, text, weight in CRITERIA)
    rows = ""
    for proposal in PROPOSALS:
        cells = "".join(f"<td>{proposal['scores'][key]}</td>" for key, _, _ in CRITERIA)
        rows += f"<tr><td><a href='#p{proposal['n']}'>{proposal['n']} · {html.escape(proposal['name'])}</a></td>{cells}<td><b>{total(proposal['scores'])}</b></td></tr>"
    return f"<div class='scroll'><table><tr><th>proposal</th>{head}<th>weighted</th></tr>{rows}</table></div>"


def build(media: Path) -> str:
    criteria = "".join(f"<li><b>{key} ×{weight}</b>: {html.escape(text)}</li>" for key, text, weight in CRITERIA)
    cards = "".join(proposal_card(proposal) for proposal in PROPOSALS)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Package Template Proposals</title>
<style>
:root {{ --bg:#f6f5f1; --panel:#fff; --ink:#1c1d21; --muted:#5d616b; --line:#dedbd2; --accent:#e5322d; --hl:#ffe600; --soft:#eeece6; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#121317; --panel:#1b1d22; --ink:#ecebe6; --muted:#a2a5ad; --line:#2d3038; --soft:#202329; }} }}
:root[data-theme="dark"] {{ --bg:#121317; --panel:#1b1d22; --ink:#ecebe6; --muted:#a2a5ad; --line:#2d3038; --soft:#202329; }}
* {{ box-sizing:border-box; }} body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 system-ui,sans-serif; }}
main {{ max-width:1080px; margin:0 auto; padding:32px 16px 80px; }}
h1 {{ font-size:clamp(26px,4vw,38px); line-height:1.15; margin:0 0 10px; }} h2 {{ margin:48px 0 8px; }} h4 {{ margin:6px 0; font-size:13px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); }}
.verdict {{ background:var(--panel); border:1px solid var(--line); border-left:4px solid var(--accent); padding:14px 18px; border-radius:8px; }}
.muted {{ color:var(--muted); }} a {{ color:inherit; }}
.shots {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px; }}
figure {{ margin:0; background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:10px; }} figure img {{ width:100%; height:auto; border-radius:6px; display:block; }}
figure.wide {{ grid-column:1/-1; }} figcaption {{ font-size:14px; color:var(--muted); margin-top:6px; }}
.scroll {{ overflow-x:auto; }} table {{ border-collapse:collapse; width:100%; background:var(--panel); font-size:14px; }}
th, td {{ border:1px solid var(--line); padding:6px 9px; text-align:left; vertical-align:top; }} th {{ font-size:12px; color:var(--muted); }}
.prop {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin:16px 0; }}
.prop h3 {{ margin:0 0 6px; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }}
.num {{ background:var(--ink); color:var(--bg); border-radius:99px; width:28px; height:28px; display:inline-grid; place-items:center; font-size:15px; }}
.score {{ margin-left:auto; font:600 14px ui-monospace,monospace; color:var(--muted); }}
.two {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:18px; }} @media (max-width:700px) {{ .two {{ grid-template-columns:1fr; }} }}
.wf {{ border:1px solid var(--line); border-radius:8px; padding:8px; display:grid; gap:6px; background:var(--soft); font-size:13px; }}
.wf > div {{ border-radius:5px; padding:8px 10px; border:1px dashed var(--muted); }}
.wf-hero {{ min-height:64px; background:color-mix(in srgb, var(--hl) 35%, transparent); }} .wf-grid {{ min-height:52px; background:repeating-linear-gradient(90deg, transparent 0 31%, var(--line) 31% 33%); }}
.wf-code {{ background:#16181d; color:#e8e6df; font-family:ui-monospace,monospace; }} .wf-nav {{ background:var(--panel); }}
ol {{ margin:0; padding-left:22px; font-size:14px; }} .meta {{ font-size:14px; margin:10px 0 0; }}
.rec {{ background:color-mix(in srgb, var(--hl) 22%, var(--panel)); border:1px solid var(--line); border-radius:12px; padding:16px 18px; }}
code {{ font:13px ui-monospace,monospace; background:var(--soft); padding:1px 4px; border-radius:4px; }}
""" + round2.CSS + f"""</style></head><body><main>
<h1>One shape for every package: README + landing page</h1>
<p><b>Round 3 — built:</b> <a href="#round3">package_template, proved on two packages →</a> · <b>Round 2:</b> <a href="#round2">15 proposals →</a></p>
<p class="muted">2026-12-10 · from <code>PROJECT - Source Highlighter.md</code> · Opus 5.5</p>
<div class="verdict"><b>Yes, this is a solved problem, and the answers agree.</b> Every exemplar has the same seven pieces:
a one-line contract, a picture of the real output, a one-line install, a 3–10 line tested example, a gallery of runnable
examples, links to the four kinds of docs, and license and source links. My pick is <b>5 + 3, delivered by 4</b>: Source
Highlighter's page made standard, with its use cases as numbered <code>examples/</code> files (the
sphinx-gallery convention), applied to every repo by one template command, as blackbox_agent does now.
<br><br><b>Done today on source-highlighter:</b> syntax highlighting on all 16 code blocks (commit <code>711eca3</code>, pushed) and the
landing page set as the repo's homepage in the right-hand About column.</div>

<h2>1 · Done: syntax highlighting + the About-column link</h2>
<div class="shots">
<figure class='wide'><img src="{data_uri(media / 'before-api.png')}" alt="API code block before: one colour"><figcaption>Before (live site, commit c5c4c4e): one colour.</figcaption></figure>
<figure class='wide'><img src="{data_uri(media / 'after-api.png')}" alt="API code block after: highlighted"><figcaption>After: highlight.js, github-dark, vendored at stage time. No CDN.</figcaption></figure>
<figure><img src="{data_uri(media / 'after-card.png')}" alt="Gallery card code highlighted"><figcaption>Gallery cards re-colour when a style button rewrites the code (checked: “box” → 7 string tokens, “box” present).</figcaption></figure>
</div>
<ul>
<li><b>Why at runtime and not Pygments at build time:</b> the gallery rewrites its code on every style click, and one highlighter keeps static and live blocks the same colour.</li>
<li><b>Checked in a browser:</b> 16 of 16 blocks coloured, all 4 gallery cards drew. The only console error is <code>tests.json</code> 404, a file only CI writes. Every API output was re-run during the rebuild and is byte-identical to before.</li>
<li><b>GitHub About:</b> website set to <code>zacharyyamaoka.github.io/source-highlighter</code>, plus a description and 6 topics.</li>
<li><b>README:</b> GitHub already highlights it. Its one untagged block is now tagged <code>text</code>.</li>
</ul>

<h2>2 · Prior art: yes, there are standard templates</h2>
<ul>
<li><b>Standard Readme</b> (RichardLitt): the strictest section order. Required: Title, Short Description, Install, Usage, Contributing, License, with License last. <a href="https://github.com/RichardLitt/standard-readme/blob/main/spec.md">spec</a></li>
<li><b>Diátaxis</b>: docs come in four kinds: tutorial, how-to, reference, explanation. Scientific Python's guide recommends it. Your “use cases from simple to complex” is the <i>tutorial</i>. <a href="https://diataxis.fr/">diataxis.fr</a></li>
<li><b>The Good Docs Project / Write the Docs</b>: README templates in the same order: what and why, install, usage, help, contributing, license. <a href="https://www.thegooddocsproject.dev/template/readme">template</a></li>
<li><b>Galleries from runnable examples</b>: <a href="https://sphinx-gallery.github.io/stable/index.html">sphinx-gallery</a> (matplotlib, scikit-learn) and <a href="https://smarie.github.io/mkdocs-gallery/">mkdocs-gallery</a>. Both use a folder of <code>examples/*.py</code>, where each file's docstring is the card's title and text. They run every file and capture what it outputs.</li>
<li><b>Landing exemplars</b>: Rich's README (each feature is a code block next to a screenshot of its output), htmx.org (tagline, motivation, a 3-line quick start), FastAPI (a tutorial where every step builds on the last, built from tested files).</li>
<li><b>Generators</b>: Scientific Python's <code>cookie</code> template, and copier-uv (pawamoy) with Zensical, mkdocstrings and Read the Docs. Watch out: <b>MkDocs Material is in maintenance mode</b>. Its fixes were promised only until 2026-11-05, and its successor Zensical is still early.</li>
<li><b>pidtuna.com, judged against these</b>:
  <ul><li>Strong: the live before/after hero, and the results table checked against an outside oracle.</li>
  <li>Weak: install is fourth, below the fold. Four hero buttons compete. The quickstart is a whole program instead of 3 lines. There's no source link and no “not for” line.</li></ul></li>
</ul>

<h2>3 · Criteria, before the options</h2>
<ul>{criteria}</ul>
{score_table()}

<h2>4 · Five proposals</h2>
{cards}

<h2>5 · Your three additions (2026-12-10): scope, Built on, Used by</h2>
<p>These go into the standard, whichever proposal you pick (5's skeleton above now has them). Together, Built on and Used by
are one edge of a dependency graph, seen from each end, and every package page becomes a node you can click through, like a wiki.</p>
<div class="scroll"><table><tr><th>section</th><th>what it holds</th><th>source of truth</th><th>prior art</th></tr>
<tr><td><b>Scope</b>: in / out</td><td>What it does, and what it deliberately leaves to someone else. Source Highlighter's version: it never decides <i>what</i> to mark.</td><td>hand-written, in <code>package.toml</code></td><td>Python PEPs' “Non-goals”; Google design docs' “Goals / Non-goals”; pidtuna's three principles</td></tr>
<tr><td><b>Built on</b> (stock parts)</td><td>A table with one row per element: what is off-the-shelf (the part, with a link) and what this package builds itself, and why</td><td><code>package.toml</code> <code>[[built_on]]</code>, checked against <code>pyproject.toml</code> / <code>package.json</code></td><td>Your stock-part mapping table; GitHub “Dependencies”; crates.io / npm “Dependencies”</td></tr>
<tr><td><b>Used by</b></td><td>The projects that use this one, each with a one-line note on what for</td><td><b>generated, never hand-kept</b>: the reverse of every other package's <code>built_on</code>, collected by the hub</td><td>GitHub's “Used by” sidebar; crates.io / npm “Dependents”; libraries.io</td></tr>
</table></div>
<ul>
<li><b>Name:</b> “Used by”, the term GitHub, crates.io and npm already show people. The upstream pair is “Built on”.</li>
<li><b>Why Used by is generated:</b> a hand-written downstream list goes stale the day a new consumer appears. Each package declares only its own upstream edges, and the hub inverts them. That is the rule you already have in <code>feedback_decentralized_self_description</code>, and robot-sdk.toml's consumes/produces with <code>sdk_graph check</code> already works this way.</li>
<li><b>The graph view:</b> the hub (robot-sdk, or vibetracks for everything else) draws the whole graph. Each page shows its 1-hop neighbourhood: Built on → <b>this</b> → Used by, all linked.</li>
</ul>

<h2>6 · Recommendation</h2>
<div class="rec"><b>5 + 3, delivered by 4</b>: the page has proposal 5's fixed order, its use-case ladder and gallery
come from proposal 3's numbered <code>examples/</code> files, and proposal 4's <code>apply_template.py --check</code>
keeps every repo the same shape.
<ul>
<li><b>Why not 2</b>, even though it scores highest alone: the score rewards stock parts and a full docs tree. Your packages are small, and they win on a live hero and gallery that a generic theme fights. Its recommended base, Material, has stopped getting fixes.</li>
<li><b>Keeping 2 open:</b> because the examples follow the mkdocs-gallery file convention, moving to 2 later costs a config file and nothing else.</li>
<li><b>Next step if you pick this:</b> pull <code>scripts/build_site.py</code>'s page shell out into a <code>package_template</code> repo and apply it to source-highlighter and one other package (robot_controllers or pidtuna). Then the shape is proven on two packages.</li>
</ul></div>
{round3.render(media)}
{round2.render(media, ROUND2_VERDICT, ROUND2_NOTE)}
</main></body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--media", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    out = args.out / "package-template-proposals-2026-12-10.html"
    out.write_text(build(args.media), encoding="utf-8")
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
