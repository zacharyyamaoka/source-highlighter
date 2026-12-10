# Drop in the standard viewers

Five ready-made viewers ship in this package; see them running live on the [showcase](/source-highlighter/showcase/#viewers).

<!-- WHY (Zach, 2026-12-10): "we had the gallery, but I thought the standard viewers were out of scope, when they were
not!" These ship, are tested, and are meant to be dropped into other sites; say so first, with pictures. -->
You don't have to build a viewer. Five ready-made ones come in this package; see them running live on the
[landing page](/source-highlighter/showcase/#viewers). Drop the pages into any site or app
with one command, shadcn-style: the files are copied into your repo, pinned by commit and sha256 in `VENDOR.json`:

```bash
python3 /home/bam/source-highlighter/scripts/vendor.py --ref main --into /path/to/app/static/source-highlighter
```

| Viewer | For | Use it |
|---|---|---|
| **`open.html`** | one stored source opened at the cited value, from a plain link; no server | `open.html?src=…&where=…` ([§7](../explanation/contract.md#7-open-a-source-at-a-location-with-no-server-added-2026-11-24)) |
| **Lens** (`lens.html`) | a whole reference set, one reference per page, with statuses and details | `lens.html?refs=refs.json#ref=<id>`, or `uv run source-highlighter view refs.json` |
| **Peek** (`peek.js`) | hover a value in *any* page for a crop of the source at its mark; click to pin | one `<script type="module" src=".../peek.js" data-refs="refs.json">` tag |
| **ES module** (`source-highlighter.js`) | the drawing engine all of them use, for your own app | `highlight(el, {source, locations, style})` ([Drop it into an app](../how-to/drop-it-into-an-app.md)) |
| **`.show()`** | look at it from Python or a notebook | `Source.from_file(…).highlight(…).show("box")` |

**`open.html`**: the cited value bold, every other value cited on the same file faint, with an "N other marks"
checkbox to hide them. Two ways to pass the others: `&also=<label>|<place>` (repeatable) beside `src`/`where`, or
`refs=<refs.json>&focus=<id>` to take them from a Lens reference set ([§7](../explanation/contract.md#7-open-a-source-at-a-location-with-no-server-added-2026-11-24)).

```text
open.html?src=sources/lrs-350.pdf&where=page%3D2%26text%3D349.2W&label=Rated%20power&also=Model%7Cpage%3D2%26text%3DLRS-350-36
open.html?refs=refs.json&focus=rated-power
```

<img src="/source-highlighter/showcase/media/viewers/open-also.jpg" alt="open.html: the LRS-350-36 rated power boxed, four other values on the same PDF faint, and the &quot;4 other marks&quot; checkbox" loading="lazy">

**Lens**: one reference per page, ‹ › through the set, status, live and stored links, Details panel.

<img src="/source-highlighter/showcase/media/viewers/lens.jpg" alt="Lens on a six-reference set, rated power spotlit on the LRS-350 datasheet" loading="lazy">

**Peek**: the host page is left alone except a dotted underline; hover shows the crop, click pins a panel.

```html
<script type="module" src="source-highlighter/peek.js" data-refs="refs.json" data-static></script>
…rated at <span data-ref="rated-power">349.2 W</span>
```

<img src="/source-highlighter/showcase/media/viewers/peek.jpg" alt="Peek: hovering 349.2 W on a plain page shows a crop of the datasheet at that value" loading="lazy">

**`.show()`**: draws the marks and opens the page in your browser (never over your window), or inline in Jupyter.

<img src="/source-highlighter/showcase/media/viewers/show.jpg" alt="The page .show() writes: two boxed values on the LRS-350 datasheet" loading="lazy">

These are deliberately plain. Details: [Open a source at a Location](../how-to/open-a-source-at-a-location.md),
[View a reference set](../how-to/view-a-reference-set.md).
