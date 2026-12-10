# Domain model

The types this package speaks, with their fields and functions: first as Python stubs (what you'd type
to use them; bodies are `...`), then as blocks. Both are drawn
from the code on every docs build (`tools/mkdocs_hooks/domain_model.py`), so they can't drift. Arrows: `<|--` the
other type is a kind of this one, `-->` a field holds the other type, `..>` a function or method returns it. Boxes
group the types by module.

How one becomes the next:

- **`Source`** (from source_capture) is the thing cited: a file, a URL or text, frozen. The **selectors** (`PageBox`,
  `Page`, `TextQuote`, `TextPosition`, `Css`, `XPath`, `TableCell`, `Note`) name a place in it; each stands for a
  contract §2 Location dict.
- **`highlight(source, locations, style)`** makes a **`Highlighted`**: the source plus one **`Layer`** per call
  (locations + a **`Style`**). Calling `.highlight()` again adds a layer; the style can wait until `.show()`.
- Drawing it (`.save()`, `.show()`, or **`render()`** on a path) anchors each Location to **`Rect`**s and returns a
  **`RenderResult`**: the **`Mark`**s it drew and the **`Unresolved`** Locations it refused, each with its reason.

<!-- domain-model — generated from the public API (Griffe) at build time -->
