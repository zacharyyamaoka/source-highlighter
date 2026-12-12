"""Make the pictures the docs pages show, from the package itself on the test fixtures, into docs/assets/.

    uv run python scripts/build_docs_media.py          # styles, anchoring, CLI output; + the demo page screenshot

WHY generated, not hand-made (Zach, 2026-12-10: "A picture is worth 1000 words … where ever possible include
diagrams, videos, images"; AGENTS.md "Show, don't tell": every picture shows the REAL thing): each image is this
package's own output on a committed fixture, so re-running this script after a drawing change refreshes the docs.
The hero video is recorded separately (scripts/build_site.py) and copied into docs/assets/ from showcase/media/.
"""

from __future__ import annotations

import functools
import json
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from source_highlighter import STYLES, render

REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests" / "fixtures"
ASSETS = REPO / "docs" / "assets"

J60 = FIXTURES / "j60-joint.pdf"
J60_LOCATIONS = json.loads((FIXTURES / "j60-joint.locations.json").read_text(encoding="utf-8"))
# The peak-torque row of the J60 spec table: its label and both models' values (page 2).
J60_ROW = [loc for loc in J60_LOCATIONS if loc["id"].startswith("peak-torque")]
J60_CROP = (0.10, 0.265, 0.90, 0.355)  # fractions of page 2: the row with a line of context above and below

AK80 = FIXTURES / "cubemars-ak80-9.html"
AK80_LOCATIONS = json.loads((FIXTURES / "cubemars-ak80-9.html.locations.json").read_text(encoding="utf-8"))


def _font(size: int) -> ImageFont.ImageFont:
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _crop(path: Path, box: tuple[float, float, float, float]) -> Image.Image:
    page = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = box
    return page.crop((int(x0 * page.width), int(y0 * page.height), int(x1 * page.width), int(y1 * page.height)))


def _captioned(image: Image.Image, caption: str) -> Image.Image:
    band = 34
    out = Image.new("RGB", (image.width, image.height + band), "white")
    out.paste(image, (0, band))
    ImageDraw.Draw(out).text((10, 7), caption, fill="#1c1d21", font=_font(18))
    return out


def _stack(images: list[Image.Image], gap: int = 8) -> Image.Image:
    width = max(image.width for image in images)
    out = Image.new("RGB", (width, sum(image.height for image in images) + gap * (len(images) - 1)), "#dedbd2")
    y = 0
    for image in images:
        out.paste(image, (0, y))
        y += image.height + gap
    return out


def _save(image: Image.Image, name: str) -> Path:
    path = ASSETS / name
    if path.suffix == ".jpg":
        image.save(path, quality=85, optimize=True, progressive=True)
    else:
        image.save(path, optimize=True)
    print(f"{path.relative_to(REPO)}  {image.width}x{image.height}  {path.stat().st_size // 1024} KB")
    return path


def styles_strip(scratch: Path) -> None:
    """The same three Locations on the J60 datasheet, drawn in each of the five styles."""
    rows = []
    for style in STYLES:
        result = render(J60, J60_ROW, style, scratch / f"j60-{style}.png", page=2)
        rows.append(_captioned(_crop(Path(result.outputs[0]), J60_CROP), f'"{style}"'))
    _save(_stack(rows), "styles.jpg")


def anchoring_pair(scratch: Path) -> None:
    """Geometry-anchored (a page box on a PDF) beside text-anchored (DOM ranges on an archived HTML page)."""
    pdf = render(J60, J60_ROW, "box", scratch / "anchor-pdf.png", page=2)
    pdf_image = _captioned(_crop(Path(pdf.outputs[0]), J60_CROP), "geometry-anchored: {page, box} on a PDF")
    html = render(AK80, AK80_LOCATIONS, "box", scratch / "anchor-html.png")
    page = Image.open(html.outputs[0]).convert("RGB")
    rects = [mark.rect for mark in html.marks]
    xs = [r.x0 for r in rects] + [r.x1 for r in rects]
    ys = [r.y0 for r in rects] + [r.y1 for r in rects]
    pad = 60
    crop = page.crop((max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad),
                      min(page.width, int(max(xs)) + pad), min(page.height, int(max(ys)) + pad)))
    html_image = _captioned(crop, "text-anchored: {html} ranges on an archived page")
    scale = pdf_image.width / html_image.width
    html_image = html_image.resize((pdf_image.width, int(html_image.height * scale)), Image.LANCZOS)
    _save(_stack([pdf_image, html_image]), "anchoring.jpg")


def cli_output(scratch: Path) -> None:
    """Exactly the how-to's CLI command, its PNG cropped to the marks."""
    out = scratch / "j60-spotlight.png"
    subprocess.run([sys.executable, "-m", "source_highlighter.cli", str(J60), "--locations",
                    str(FIXTURES / "j60-joint.locations.json"), "--style", "spotlight", "--out", str(out)],
                   check=True, capture_output=True, cwd=REPO)
    page_two = sorted(scratch.glob("j60-spotlight*.png"))
    path = next((p for p in page_two if "2" in p.stem.split("spotlight")[-1]), page_two[0])
    _save(_crop(path, (0.05, 0.12, 0.95, 0.40)), "cli-spotlight.jpg")


class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def demo_screenshot() -> None:
    """The demo playground (scripts/build_demo.py), served on a free port, as a reader would first see it."""
    from playwright.sync_api import sync_playwright

    subprocess.run([sys.executable, str(REPO / "scripts" / "build_demo.py")], check=True, cwd=REPO, capture_output=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(REPO / "demo")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 760})
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/index.html")
            page.wait_for_timeout(2500)
            shot = Path(tempfile.mkdtemp()) / "demo.png"
            page.screenshot(path=str(shot))
            browser.close()
        _save(Image.open(shot).convert("RGB"), "demo.jpg")
    finally:
        server.shutdown()


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sh-docs-media-") as scratch:
        scratch = Path(scratch)
        styles_strip(scratch)
        anchoring_pair(scratch)
        cli_output(scratch)
    if "--no-demo" not in sys.argv:
        demo_screenshot()


if __name__ == "__main__":
    main()
