"""The API gate: one test per promise in the API list (docs/reference/index.md, "At a glance"; was README `## API`), calling it exactly as a user would.

Public imports only (`source_highlighter`, the `source-highlighter` CLI's `main`, the shipped `open.html`, the ES
module, `scripts/vendor.py`), real fixtures from tests/fixtures, no internet (a local http.server where a URL is
needed), no visible browser (headless Chromium only). The deeper pixel/geometry proofs live in the other test files;
these pin that each promise holds end to end. Rerun: `uv run --directory /home/bam/source-highlighter pytest -q`.
"""

from __future__ import annotations

import functools
import hashlib
import json
import shutil
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pypdfium2 as pdfium
import pytest
from PIL import Image

import source_capture
import source_highlighter
from source_highlighter import (
    STYLES,
    Css,
    Highlighted,
    Note,
    Page,
    PageBox,
    RenderResult,
    Source,
    TableCell,
    TextPosition,
    TextQuote,
    XPath,
    highlight,
    render,
)
from source_highlighter.cli import main as cli

from .conftest import CUBEMARS_HTML, CUBEMARS_MD, EROB_JPG, EROB_LOCATIONS, FIXTURES, J60_PDF, REPO, draw, load_locations, pixels

LRS_PDF = FIXTURES / "lrs-350.pdf"
J60 = {location["id"]: location for location in load_locations("j60-joint.locations.json")}
PEAK_TORQUE = J60["peak-torque-j60-6"]
WEIGHT = J60["weight-j60-6"]


def page_box(location: dict, **extras) -> PageBox:
    x0, y0, x1, y1 = location["box"]
    return PageBox(location["page"], x0, y0, x1 - x0, y1 - y0, **extras)


def mark_rects(result: RenderResult) -> list[list[float]]:
    return [[round(value, 3) for value in mark.rect.as_list()] for mark in result.marks]


@pytest.fixture(autouse=True)
def _no_window_no_shared_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("SOURCE_MSGS_CACHE", str(tmp_path / "cache"))
    monkeypatch.setenv("SOURCE_HIGHLIGHTER_SHOW_DIR", str(tmp_path / "shown"))
    monkeypatch.delenv("SOURCE_HIGHLIGHTER_BACKEND", raising=False)

    def never(*args, **kwargs):
        raise AssertionError("a test must never open a browser window")

    monkeypatch.setattr(webbrowser, "open", never)


@pytest.fixture
def local_site(tmp_path):
    """A plain static HTTP server over a folder of fixture files on 127.0.0.1: the "internet" for URL promises."""
    root = tmp_path / "www"
    root.mkdir()
    shutil.copyfile(LRS_PDF, root / "lrs-350.pdf")

    class Quiet(SimpleHTTPRequestHandler):
        hits: list[str] = []

        def do_GET(self):
            Quiet.hits.append(self.path)
            super().do_GET()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    server.hits = Quiet.hits
    server.base = f"http://127.0.0.1:{server.server_address[1]}"
    yield server
    server.shutdown()
    server.server_close()


def reference_set(tmp_path, base: str) -> Path:
    """Two References over the LRS-350 datasheet: one still served byte-identical, one whose URL is gone."""
    sha = hashlib.sha256(LRS_PDF.read_bytes()).hexdigest()
    stored = {"pdf": str(LRS_PDF)}
    refs = [
        {"id": "rated-power", "label": "Rated power — LRS-350-36", "quote": "349.2W", "locations": [{"page": 2, "quote": "349.2W"}],
         "source": {"url": f"{base}/lrs-350.pdf", "sha256": sha, "retrieved_at": "2026-10-29T19:44:27Z", "stored": stored}},
        {"id": "moved-away", "label": "Rated power — gone", "locations": [{"page": 2, "quote": "349.2W"}],
         "source": {"url": f"{base}/gone.pdf", "sha256": sha, "retrieved_at": "2026-10-29T19:44:27Z", "stored": stored}},
    ]
    refs_path = tmp_path / "refs.json"
    refs_path.write_text(json.dumps(refs, ensure_ascii=False), encoding="utf-8")
    return refs_path


# ---- Python: Source in, Highlighted out -----------------------------------------------------------------------------


def test_highlight_turns_a_source_a_path_or_a_url_into_a_highlighted(local_site):
    """highlight(Source | path | http(s) URL, locations) -> Highlighted; a URL stays a link, fetched only when drawn."""
    source = Source.from_file(J60_PDF)
    from_source = highlight(source, page_box(PEAK_TORQUE))
    from_path = highlight(str(J60_PDF), page_box(PEAK_TORQUE))
    from_url = highlight(f"{local_site.base}/lrs-350.pdf", "page=2&text=349.2W")
    assert all(isinstance(value, Highlighted) for value in (from_source, from_path, from_url))
    assert from_source.source is source and from_path.source.sha256 == source.sha256
    assert from_url.source.origin == f"{local_site.base}/lrs-350.pdf" and not from_url.source.is_saved
    assert local_site.hits == []  # a link only: nothing fetched yet


def test_highlight_accumulates_onto_a_highlighted_and_leaves_it_unchanged():
    """highlight(Highlighted, more) -> a new Highlighted with the locations added; exact duplicates dropped."""
    first = highlight(Source.from_file(J60_PDF), page_box(PEAK_TORQUE))
    both = highlight(first, [page_box(WEIGHT), page_box(PEAK_TORQUE)])
    assert [location.compact() for location in both.layers[0].locations] == [page_box(PEAK_TORQUE).compact(), page_box(WEIGHT).compact()]
    assert len(first.layers[0].locations) == 1
    with pytest.raises(AttributeError):
        first.layers = ()  # frozen: a value, never mutated


def test_chained_methods_are_the_function():
    """Source.highlight(locs) and Highlighted.highlight(more) are highlight(...) as a chain: the same value."""
    source = Source.from_file(J60_PDF)
    chained = source.highlight(page_box(PEAK_TORQUE)).highlight(page_box(WEIGHT))
    called = highlight(highlight(source, page_box(PEAK_TORQUE)), page_box(WEIGHT))
    assert [(layer.locations, layer.style) for layer in chained.layers] == [(layer.locations, layer.style) for layer in called.layers]


def test_a_selector_its_compact_string_and_its_dict_draw_the_same_marks(tmp_path):
    """A location is a selector, its compact string, or a CONTRACT §2 dict — all three draw the same rectangles."""
    source = Source.from_file(J60_PDF)
    selector = page_box(PEAK_TORQUE, id="a")
    by_selector = source.highlight(selector).save(tmp_path / "selector.png", "box")
    by_string = source.highlight(selector.compact()).save(tmp_path / "string.png", "box")
    by_dict = source.highlight({**PEAK_TORQUE, "id": "a"}).save(tmp_path / "dict.png", "box")
    assert mark_rects(by_selector) == mark_rects(by_string) == mark_rects(by_dict) != []


def test_source_and_the_eight_selectors_are_source_captures():
    """Source and the eight selectors are re-exported from source_capture: one import does it all, one type each."""
    for name, exported in {"Source": Source, "PageBox": PageBox, "Page": Page, "TextQuote": TextQuote, "TextPosition": TextPosition,
                           "XPath": XPath, "Css": Css, "TableCell": TableCell, "Note": Note}.items():
        assert exported is getattr(source_capture, name), name


# ---- Python: drawing — the style is chosen when it is drawn ---------------------------------------------------------


def test_style_is_chosen_at_save_and_the_value_is_unchanged(tmp_path):
    """.save(path, style, color=…) draws in that style for this drawing only; the Highlighted keeps its own."""
    highlighted = Source.from_file(J60_PDF).highlight(page_box(PEAK_TORQUE))
    as_box = highlighted.save(tmp_path / "box.png", "box", color="#d33")
    as_spotlight = highlighted.save(tmp_path / "spotlight.png", "spotlight")
    assert isinstance(as_box, RenderResult)
    assert [mark.style for mark in as_box.marks] == ["box"] and [mark.style for mark in as_spotlight.marks] == ["spotlight"]
    assert mark_rects(as_box) == mark_rects(as_spotlight)
    assert highlighted.layers[0].style_dict == {"name": "highlight"}


def test_the_five_styles_each_draw_a_distinct_picture(tmp_path):
    """STYLES is highlight, box, underline, spotlight, blackout, and each one paints the page differently."""
    assert tuple(STYLES) == ("highlight", "box", "underline", "spotlight", "blackout")
    highlighted = Source.from_file(J60_PDF).highlight(page_box(PEAK_TORQUE))
    drawn = {style: pixels(Path(highlighted.save(tmp_path / f"{style}.png", style).outputs[0])) for style in STYLES}
    plain = pixels(Path(render(J60_PDF, [], "highlight", tmp_path / "plain.png", page=2).outputs[0]))
    for style, picture in drawn.items():
        assert picture.shape == plain.shape and (picture != plain).any(), f"{style} drew nothing"
    pictures = list(drawn.values())
    assert all((a != b).any() for index, a in enumerate(pictures) for b in pictures[index + 1 :])


def test_pdf_saves_a_png_per_marked_page_or_a_vector_marked_pdf(tmp_path):
    """A PDF saves as one PNG per marked page, or — to a .pdf path — as a vector-marked PDF of every page."""
    highlighted = Source.from_file(J60_PDF).highlight([PageBox(1, 0.4, 0.1, 0.3, 0.1), page_box(PEAK_TORQUE)], "box")
    pngs = highlighted.save(tmp_path / "marked.png")
    assert pngs.outputs == [str(tmp_path / "marked-p1.png"), str(tmp_path / "marked-p2.png")]
    vector = highlighted.save(tmp_path / "marked.pdf")
    assert vector.outputs == [str(tmp_path / "marked.pdf")] and len(vector.marks) == 2
    original, marked = pdfium.PdfDocument(str(J60_PDF)), pdfium.PdfDocument(str(tmp_path / "marked.pdf"))
    try:
        assert len(marked) == len(original)
        assert (pixels(marked[1].render(scale=1).to_pil()) != pixels(original[1].render(scale=1).to_pil())).any()
    finally:
        marked.close()
        original.close()


def test_an_image_saves_as_an_image_of_the_same_size(tmp_path):
    """An image source saves as an image of the same size, marked."""
    result = highlight(str(EROB_JPG), load_locations(EROB_LOCATIONS)).save(tmp_path / "erob.png", "box")
    assert len(result.marks) == 3 and result.unresolved == []
    assert Image.open(result.outputs[0]).size == Image.open(EROB_JPG).size


def test_an_html_page_saves_as_a_png_laid_out_by_headless_chromium(tmp_path):
    """An HTML source is laid out by headless Chromium and saved as a PNG, every location marked."""
    locations = load_locations("cubemars-ak80-9.html.locations.json")
    result = highlight(str(CUBEMARS_HTML), locations).save(tmp_path / "page.png", "highlight")
    assert result.unresolved == [] and sorted(mark.id for mark in result.marks) == sorted(location["id"] for location in locations)
    assert Image.open(result.outputs[0]).format == "PNG"


def test_text_saves_as_a_self_contained_html_page(tmp_path):
    """A text / markdown source saves as a self-contained .html page carrying its own drawing code."""
    result = highlight(str(CUBEMARS_MD), load_locations("cubemars-ak80-9-spec.md.locations.json")).save(tmp_path / "spec.html")
    assert result.outputs == [str(tmp_path / "spec.html")] and result.unresolved == []
    page = (tmp_path / "spec.html").read_text(encoding="utf-8")
    assert "Rated torque (Nm)" in page and "export function highlight" in page and "<script src=" not in page


def test_what_cannot_be_placed_is_reported_with_why_never_guessed(tmp_path):
    """A location that cannot be placed lands in result.unresolved with its reason; nothing is drawn for it."""
    result = Source.from_file(J60_PDF).highlight([PageBox(9, 0.1, 0.1, 0.1, 0.1), TableCell(3, 2), page_box(PEAK_TORQUE)]).save(tmp_path / "o.png")
    assert len(result.marks) == 1
    assert [entry.index for entry in result.unresolved] == [0, 1]
    assert all(entry.reason for entry in result.unresolved)


def test_show_writes_a_page_and_opens_nothing_when_headless(tmp_path):
    """.show(style) writes an HTML page of the drawing and returns it; under pytest / no display it opens nothing."""
    shown = Source.from_file(J60_PDF).highlight(page_box(PEAK_TORQUE)).show("spotlight")
    assert shown.suffix == ".html" and shown.is_relative_to(tmp_path / "shown")
    assert "<img" in shown.read_text(encoding="utf-8") and list(shown.parent.glob("*.png"))


def test_render_draws_a_file_from_contract_locations(tmp_path):
    """render(path | Source, locations, style, out) -> RenderResult, locations as CONTRACT §2 dicts or a JSON path."""
    by_list = render(J60_PDF, list(J60.values()), "underline", tmp_path / "list.png")
    by_file = render(J60_PDF, str(FIXTURES / "j60-joint.locations.json"), "underline", tmp_path / "file.png")
    by_source = render(Source.from_file(J60_PDF), list(J60.values()), "underline", tmp_path / "source.png")
    assert len(by_list.marks) == len(J60) and by_list.unresolved == []
    assert mark_rects(by_list) == mark_rects(by_file) == mark_rects(by_source)


# ---- CLI --------------------------------------------------------------------------------------------------------------


def test_cli_draws_and_prints_outputs_marks_and_unresolved(tmp_path, capsys):
    """`source-highlighter <source> --locations … --style … --out …` writes the file and prints the result as JSON."""
    out = tmp_path / "cli.png"
    code = cli([str(J60_PDF), "--locations", str(FIXTURES / "j60-joint.locations.json"), "--style", "spotlight", "--out", str(out)])
    report = json.loads(capsys.readouterr().out)
    assert code == 0 and report["outputs"] == [str(out)] and out.is_file()
    assert len(report["marks"]) == len(J60) and report["unresolved"] == []


def test_cli_check_writes_a_status_per_reference(tmp_path, local_site, capsys):
    """`source-highlighter check refs.json --out statuses.json` gives each Reference its §6 status and why."""
    refs_path, out = reference_set(tmp_path, local_site.base), tmp_path / "statuses.json"
    assert cli(["check", str(refs_path), "--out", str(out)]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed == json.loads(out.read_text(encoding="utf-8"))
    statuses = printed["statuses"]
    assert statuses["rated-power"]["status"] == "live"
    assert statuses["moved-away"]["status"] == "unreachable" and statuses["moved-away"]["why"]


def test_cli_view_serves_lens_on_localhost_and_opens_no_browser(tmp_path, local_site):
    """`source-highlighter view refs.json --port 0` serves Lens on 127.0.0.1 and prints its URL."""
    refs_path = reference_set(tmp_path, local_site.base)
    process = subprocess.Popen([sys.executable, "-m", "source_highlighter.cli", "view", str(refs_path), "--port", "0"], stdout=subprocess.PIPE, text=True)
    try:
        url = process.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        with urllib.request.urlopen(url, timeout=10) as response:
            assert response.status == 200 and b"lens.js" in response.read()
        with urllib.request.urlopen(url + "stored/rated-power/pdf", timeout=10) as response:
            assert response.read() == LRS_PDF.read_bytes()
    finally:
        process.terminate()  # by the PID we started, never by port
        process.wait(timeout=10)


def test_cli_state_writes_sizes_and_statuses_with_no_machine_paths(tmp_path, local_site):
    """`source-highlighter state refs.json --out state.json` writes what Lens needs for a static folder, no local paths."""
    refs_path, out = reference_set(tmp_path, local_site.base), tmp_path / "state.json"
    assert cli(["state", str(refs_path), "--out", str(out)]) == 0
    state = json.loads(out.read_text(encoding="utf-8"))
    assert state["files"]["rated-power"]["pdf"] == {"kept": True, "bytes": LRS_PDF.stat().st_size}
    assert str(tmp_path) not in out.read_text(encoding="utf-8") and str(REPO) not in out.read_text(encoding="utf-8")


# ---- JS: the ES module, open.html, vendoring --------------------------------------------------------------------------


def test_es_module_highlight_draws_marks_and_reports_unresolved(harness):
    """highlight(el, {source, locations, style}) draws each mark in the page and resolves .ready with marks + unresolved."""
    locations = list(J60.values()) + [{"id": "lost", "page": 9, "box": [0.1, 0.1, 0.2, 0.2]}]
    drawn = draw(harness, {"kind": "pdf", "url": "/tests/fixtures/j60-joint.pdf"}, locations, "box")
    assert sorted(mark["id"] for mark in drawn["drawn"]) == sorted(J60)
    assert [entry["location"]["id"] for entry in drawn["result"]["unresolved"]] == ["lost"]
    assert harness.errors == []


@pytest.fixture(scope="module")
def vendored(tmp_path_factory):
    """The folder `scripts/vendor.py` writes, beside a stored copy, served by a plain static server."""
    if not (REPO / "js" / "node_modules" / "pdfjs-dist").exists():
        pytest.skip("PDF.js not installed: run `pnpm --dir js install`")
    root = tmp_path_factory.mktemp("vendored-site")
    subprocess.run([sys.executable, str(REPO / "scripts" / "vendor.py"), "--worktree", "--into", str(root / "sh")], check=True, capture_output=True)
    (root / "sources").mkdir()
    shutil.copyfile(LRS_PDF, root / "sources" / LRS_PDF.name)

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield root, f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def test_vendor_copies_the_viewers_pinned_by_sha256(vendored):
    """scripts/vendor.py --into DIR writes open.html, Lens, Peek, the module and pdf.js, with VENDOR.json re-checkable."""
    root, _ = vendored
    for name in ("open.html", "lens.html", "peek.js", "source-highlighter.js", "source-msgs.js", "LICENSE", "VENDOR.json"):
        assert (root / "sh" / name).is_file(), name
    check = subprocess.run([sys.executable, str(REPO / "scripts" / "vendor.py"), "--check", str(root / "sh")], capture_output=True, text=True)
    assert check.returncode == 0, check.stdout + check.stderr


def test_open_html_marks_the_cited_place_from_a_plain_url(vendored, chromium):
    """open.html?src=…&where=… opens the stored copy at the cited page with the cited words marked, no server code."""
    _, base = vendored
    query = urllib.parse.urlencode({"src": "../sources/lrs-350.pdf", "where": "page=2&text=349.2W", "label": "Rated power"})
    context = chromium.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    problems: list[str] = []
    page.on("pageerror", lambda error: problems.append(str(error)))
    try:
        page.goto(f"{base}/sh/open.html?{query}")
        page.wait_for_function("['1', 'error', 'blocked'].includes(document.body.dataset.ready)", timeout=30000)
        assert page.evaluate("document.body.dataset.status") == "marked"
        marks = page.evaluate("[...document.querySelectorAll('.sh-mark')].map((m) => Number(m.closest('.sh-page').dataset.sourcePage || 1))")
        assert marks == [2]
        assert problems == []
    finally:
        context.close()
