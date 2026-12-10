"""
02 · Name a place: the eight selectors
======================================

Text-anchored (`TextQuote`, `TextPosition`, `XPath`, `Css`, `TableCell`, `Note`) and geometry-anchored (`PageBox`,
`Page`). Each has a compact string, the form a caller stores, and the contract §2 Location dict it stands for.
"""

from source_highlighter import Css, Note, Page, PageBox, TableCell, TextPosition, TextQuote, XPath

for selector, kind in [
    (TextQuote("20 Nm", prefix="Rated torque ", suffix=" Peak"), "html"),
    (TextPosition(840, 846), "text"),
    (PageBox(2, 0.61, 0.40, 0.07, 0.02), "pdf"),
    (Page(33), "pdf"),
    (XPath("/html/body/main/table[2]/tr[3]/td[2]"), "html"),
    (Css("table.spec td.value"), "html"),
    (TableCell(3, 2), "html"),
    (Note(heading="Pricing"), "text"),
]:
    print(f"{type(selector).__name__:12} {selector.anchor:8} {selector.compact()}")
    print(f"{'':21} → {selector.to_location(kind)}")
