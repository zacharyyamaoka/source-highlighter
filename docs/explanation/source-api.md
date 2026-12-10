# The `Source` API (PEP 0001)

Why one frozen type, and how highlights and styles relate. The decision record is [PEP 0001](../peps/0001-the-source-type.md).

```python
from source_highlighter import PageBox, Source, highlight

src = Source.from_file("tests/fixtures/j60-joint.pdf")            # or Source.from_url(url).capture(), from_text(...)
marked = highlight(src, "page=2&xywh=percent:19.2,30.9,6.4,0.8")  # Source in, Highlighted out
marked = highlight(marked, PageBox(2, 0.19, 0.31, 0.07, 0.01))     # a Highlighted in: the locations accumulate
marked = src.highlight("page=2&xywh=percent:19.2,30.9,6.4,0.8").highlight(PageBox(2, 0.19, 0.31, 0.07, 0.01))  # the same, chained
marked.show("spotlight")                                           # style at show time; headless under pytest / no display
marked.save("marked.png", "box", color="#d33")                     # same highlights, another style
```

<!-- WHY (Zach, 2026-12-10): "you set the style when you show it, the highlights remain the same", and highlights
added in a batch or again later just accumulate. -->
**Highlights accumulate; the style is picked when you draw.** `.highlight()` on a `Highlighted` returns a new value
with the locations added (an exact duplicate is dropped). `.show(style)` / `.save(path, style)` draw every layer in
that style, plus `color=`, `opacity=`, `padding=`, `label=`; the value itself does not change. Layers in their own
styles still work: `src.highlight(a, "box").highlight(b, "underline").show()` draws two layers.

<figure markdown>
![The same highlights drawn in each of the five styles](../assets/styles.jpg){ width="640" }
<figcaption>One <code>Highlighted</code>, five draws: the locations stay, only the style passed to <code>.save()</code> changes.</figcaption>
</figure>

`Source` is one frozen type however it is made (`from_url`, `from_file`, `from_text`, `from_bundle` for an
`markdownify capture` folder, `from_dict`); its verbs are `.capture(config)` and `.highlight(locations)`
(= `highlight(src, locations)`) → `Highlighted`, which `.highlight()`s more, `.restyled()`, `.show()`s (browser, notebook, or nothing: `SOURCE_HIGHLIGHTER_BACKEND=none`) or `.save()`s.
Locations are eight selectors in two families — text-anchored `TextQuote`, `TextPosition`, `XPath`, `Css`,
`TableCell`, `Note`; geometry-anchored `PageBox`, `Page` — each with a compact string (`text=…`, `char=…`,
`page=…&xywh=percent:…`) and a CONTRACT §2 dict. `Source` and the selectors live in
[source_capture](https://github.com/zacharyyamaoka/source_capture) ("Raw in, Source out"), stdlib only at its core, so
the other source apps can import them without this one; `Highlighted` lives here ("Source in, Highlighted out").
Markdown of a source is [markdownify](https://github.com/zacharyyamaoka/markdownify)'s. Why and how: [PEP 0001](../peps/0001-the-source-type.md).
