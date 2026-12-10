"""Source Highlighter: source + locations + style in, the source highlighted out (docs/explanation/contract.md).

    from source_highlighter import PageBox, Source, highlight
    highlight(Source.from_file("datasheet.pdf"), PageBox(2, 0.61, 0.40, 0.07, 0.02)).show("box")
    Source.from_url(url).capture().highlight(a).highlight(b).show("spotlight")     # the same, chained

Source in, Highlighted out (Zach, 2026-12-10). `Source` and the selectors are source_capture's (PEP 0001, amended
2026-12-10), re-exported so one import does it all; `Highlighted` and `highlight()` are this package's.
"""

__version__ = "0.1.0"

from source_capture import (
    Css,
    Note,
    Page,
    PageBox,
    Source,
    TableCell,
    TextPosition,
    TextQuote,
    Unconvertible,
    XPath,
    from_location,
    parse,
)

from .api import highlight
from .highlighted import Highlighted, Layer
from .geometry import STYLE_DEFAULTS, STYLES, Mark, Rect, RenderResult, Style, Unresolved, normalize_style
from .render import render, source_kind

__all__ = [
    "STYLES",
    "STYLE_DEFAULTS",
    "Css",
    "Highlighted",
    "Layer",
    "Mark",
    "Note",
    "Page",
    "PageBox",
    "Rect",
    "RenderResult",
    "Source",
    "Style",
    "TableCell",
    "TextPosition",
    "TextQuote",
    "Unconvertible",
    "Unresolved",
    "XPath",
    "from_location",
    "highlight",
    "normalize_style",
    "parse",
    "render",
    "source_kind",
]
