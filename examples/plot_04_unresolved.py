"""
04 · What it refuses
====================

A Location that cannot be anchored on the source is never guessed: it comes back in `unresolved` with the reason,
and everything else is still drawn. Here a table cell (an HTML selector) is asked of a PDF.
"""

import tempfile
from pathlib import Path

from source_highlighter import Source, TableCell

FIXTURES = next(d / "tests/fixtures" for d in (Path.cwd(), *Path.cwd().parents) if (d / "tests/fixtures").is_dir())
out = Path(tempfile.mkdtemp(prefix="sh-gallery-"))

src = Source.from_file(FIXTURES / "j60-joint.pdf")
result = src.highlight([TableCell(3, 2), "page=2&xywh=percent:19,30.9,6.4,0.8"], "box").save(out / "mixed.png")
print(len(result.marks), "drawn")
for entry in result.unresolved:
    print(entry.location, "→", entry.reason)
