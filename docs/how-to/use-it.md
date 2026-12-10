# Use it from Python, the CLI or JS

The same marks from three doors: the CLI, `render()` in Python, and `highlight()` in the ES module.

```bash
uv sync && pnpm --dir js install
uv run source-highlighter tests/fixtures/j60-joint.pdf --locations tests/fixtures/j60-joint.locations.json --style spotlight --out out/j60-spotlight.png
```

The CLI prints `{"outputs", "marks", "unresolved"}` as JSON; unresolvable Locations are also named on stderr.
Options: `--color --opacity --padding --width --label --page N --scale S --twin shot.jpg --pdf marked.pdf --layout-width W`.

<figure markdown>
![The CLI's spotlight PNG: the J60 spec table dimmed except four cited values](../assets/cli-spotlight.jpg)
<figcaption>What that command writes (page 2, cropped): four Locations spotlit on the J60 datasheet.</figcaption>
</figure>

```python
from source_highlighter import render
result = render("datasheet.pdf", locations, "box", "marked.png")   # locations: list, {"layers": [...]} or a .json path
result.outputs, result.marks, result.unresolved
```

```js
import { highlight } from "./source-highlighter.js";
const marks = highlight(container, {
  source: "datasheet.pdf",            // or {kind: "pdf"|"image"|"html"|"text", url | data | html | text}
  locations, style: "spotlight",      // or {layers: [{locations, style}]}; style may be {name, color, opacity, padding, width, label}
  pdfjs: "/vendor/pdfjs/pdf.min.mjs", // PDFs only: the pdfjs-dist module or its URL
  zoom: "fit",                        // or a number
});
const {marks: drawn, unresolved} = await marks.ready;
marks.focus("rated-torque", {zoom: 2});  // scroll (and optionally zoom) to a Location
marks.update(newLocations, "box");
marks.destroy();
```
