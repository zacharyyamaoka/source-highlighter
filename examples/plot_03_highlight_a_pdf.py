"""
03 · Highlight a PDF
====================

Highlights accumulate; the style is picked when you draw. The same two highlights on the J60 joint datasheet, saved
once boxed and once spotlit. Static PDF output needs no browser: pypdfium2 renders the page, Pillow paints the marks.
"""

import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

from source_highlighter import PageBox, Source

FIXTURES = next(directory / "tests/fixtures" for directory in (Path.cwd(), *Path.cwd().parents) if (directory / "tests/fixtures").is_dir())
out = Path(tempfile.mkdtemp(prefix="sh-gallery-"))

src = Source.from_file(FIXTURES / "j60-joint.pdf")
marked = src.highlight("page=2&xywh=percent:19.2,30.9,6.4,0.8")  # a compact string …
marked = marked.highlight(PageBox(2, 0.19, 0.31, 0.07, 0.01))  # … or a selector; they accumulate
print(marked)

boxed = marked.save(out / "boxed.png", "box", color="#d33")
spot = marked.save(out / "spotlight.png", "spotlight")
print(len(boxed.marks), "marks boxed,", len(spot.marks), "spotlit")

# %%
# The two drawings side by side, cropped to the part of page 2 where the marks are.

fig, axes = plt.subplots(2, 1, figsize=(6.4, 4))  # 16:10, the shape of a gallery card, so the picture fills it
for axis, result, title in zip(axes, (boxed, spot), ("box", "spotlight")):
    page = Image.open(result.outputs[0])
    axis.imshow(page.crop((0, int(page.height * 0.256), int(page.width * 0.6), int(page.height * 0.362))))
    axis.set_title(title, fontsize=13)
    axis.axis("off")
fig.tight_layout()  # mkdocs-gallery captures the figure; plt.show() opens it when run by hand
