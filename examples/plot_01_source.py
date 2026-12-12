"""
01 · Make a Source
==================

A link, a file or text: every entry point gives the same frozen `Source`. A link costs no network until you
`.capture()` it; a file is read, hashed and its kind sniffed.
"""

from pathlib import Path

from source_highlighter import Source

FIXTURES = next(directory / "tests/fixtures" for directory in (Path.cwd(), *Path.cwd().parents) if (directory / "tests/fixtures").is_dir())

link = Source.from_url("https://www.steadywin.cn/en/h-pd-9.html")  # a link: no network yet
print(link.kind, link.media_type, link.is_saved)

pdf = Source.from_file(FIXTURES / "j60-joint.pdf")  # read, hashed, kind sniffed
print(pdf.kind, pdf.media_type, pdf.id[:12])

note = Source.from_text("| Part | Rated torque |\n|---|---|\n| GIM4305-10 | 1 N·m |\n")
print(note.kind, note.media_type, note.text().splitlines()[2])

print(sorted(pdf.to_dict()))  # the contract §5 Reference source it round-trips to

# %%
# The three Sources side by side, each shown as what it holds: the link is still only a URL, the file is the
# datasheet itself (page 1, drawn by `.save()` with no marks yet), the text is its own lines.

import tempfile
from urllib.parse import urlsplit

import matplotlib.pyplot as plt
from PIL import Image

page = Image.open(pdf.highlight([]).save(Path(tempfile.mkdtemp(prefix="sh-gallery-")) / "page1.png").outputs[0])

figure, axes = plt.subplots(1, 3, figsize=(6.4, 4))  # 16:10, the shape of a gallery card, so the picture fills it
for axis, entry, source in zip(axes, ("from_url", "from_file", "from_text"), (link, pdf, note)):
    axis.set_title(entry, fontsize=14, family="monospace", weight="bold")
    axis.set_xticks([])
    axis.set_yticks([])
    axis.set_xlabel(f"{source.kind}\n{source.media_type}", fontsize=13)
axes[0].text(0.5, 0.6, urlsplit(link.to_dict()["url"]).hostname, ha="center", va="center", fontsize=11, transform=axes[0].transAxes)
axes[0].text(0.5, 0.4, "saved" if link.is_saved else "not fetched yet", ha="center", va="center", fontsize=11,
             color="#888", style="italic", transform=axes[0].transAxes)
axes[1].imshow(page)
axes[2].text(0.06, 0.5, "\n".join(line.strip("| ").replace(" | ", "\n  ") for line in note.text().splitlines()[::2]),
             va="center", fontsize=10, family="monospace", transform=axes[2].transAxes)
figure.tight_layout()
