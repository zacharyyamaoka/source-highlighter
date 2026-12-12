"""
04 · What it refuses
====================

A Location that cannot be anchored on the source is never guessed: it comes back in `unresolved` with the reason,
and everything else is still drawn. Here a table cell (an HTML selector) is asked of a PDF.
"""

import tempfile
from pathlib import Path

from source_highlighter import Source, TableCell

FIXTURES = next(directory / "tests/fixtures" for directory in (Path.cwd(), *Path.cwd().parents) if (directory / "tests/fixtures").is_dir())
out = Path(tempfile.mkdtemp(prefix="sh-gallery-"))

src = Source.from_file(FIXTURES / "j60-joint.pdf")
result = src.highlight([TableCell(3, 2), "page=2&xywh=percent:19,30.9,6.4,0.8"], "box").save(out / "mixed.png")
print(len(result.marks), "drawn")
for entry in result.unresolved:
    print(entry.location, "→", entry.reason)

# %%
# What was drawn: the one box that fit. The refused table cell left no mark anywhere on the page.

import matplotlib.pyplot as plt
from PIL import Image

page = Image.open(result.outputs[0])
fig, axis = plt.subplots(figsize=(6.4, 4))  # 16:10, the shape of a gallery card, so the picture fills it
axis.imshow(page.crop((0, int(page.height * 0.17), int(page.width * 0.7), int(page.height * 0.45))))
axis.set_title(f"{len(result.marks)} drawn · {len(result.unresolved)} refused, not guessed", fontsize=14)
axis.axis("off")
fig.tight_layout()
