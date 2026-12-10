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

# %%
# Two of them drawn from their own values: a text-anchored `TextQuote` (the exact text, found between its prefix and
# suffix) and a geometry-anchored `PageBox` (a box at fractions of a page), with the other six named under their kind.

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

quote = TextQuote("20 Nm", prefix="Rated torque ", suffix=" Peak").to_location("html")["html"]["text_quote"]
box = PageBox(2, 0.61, 0.40, 0.07, 0.02).to_location("pdf")

figure, (text_axis, page_axis) = plt.subplots(1, 2, figsize=(6.4, 4), width_ratios=(1.5, 1))  # 16:10, a card's shape
text_axis.axis("off")
text_axis.set_title("text-anchored", fontsize=15, weight="bold")
prefix = text_axis.text(0.0, 0.84, quote["prefix"], fontsize=13, color="#888", transform=text_axis.transAxes)
exact = text_axis.annotate(quote["exact"], xy=(1, 0), xycoords=prefix, va="bottom", fontsize=13, weight="bold",
                           bbox={"facecolor": "#ffe066", "edgecolor": "none", "pad": 2})
text_axis.annotate(quote["suffix"], xy=(1, 0), xycoords=exact, va="bottom", fontsize=13, color="#888")
text_axis.text(0.0, 0.70, "TextQuote", fontsize=12, family="monospace", color="#555", transform=text_axis.transAxes)
for row, name in enumerate(["TextPosition", "XPath", "Css", "TableCell", "Note"]):
    text_axis.text(0.0, 0.50 - row * 0.12, name, fontsize=13, family="monospace", transform=text_axis.transAxes)

page_axis.set_title("geometry-anchored", fontsize=15, weight="bold")
page_axis.add_patch(Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#555", linewidth=1.5))
(left, top, right, bottom) = box["box"]
page_axis.add_patch(Rectangle((left, top), right - left, bottom - top, facecolor="#d33", edgecolor="#d33"))
page_axis.text(0.5, 1.14, f"PageBox · page {box['page']}", ha="center", fontsize=13, family="monospace")
page_axis.text(0.5, 1.30, "Page", ha="center", fontsize=13, family="monospace")
page_axis.set_xlim(-0.05, 1.05)
page_axis.set_ylim(1.36, -0.05)  # page fractions count down from the top, as in the PDF
page_axis.set_aspect(1.414)  # an A4 page's shape
page_axis.axis("off")
figure.tight_layout()
