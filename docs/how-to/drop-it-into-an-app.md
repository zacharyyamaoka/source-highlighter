# Drop it into an app

Wire the ES module into your own app: clicks, ids, labels, links, markdown and the best-effort Locations.


```mermaid
sequenceDiagram
  participant App as Your app
  participant M as source-highlighter.js
  participant S as Source on screen
  App->>M: highlight(el, {source, locations, style})
  M->>S: render it (PDF.js · img · sandboxed iframe · pre)
  M->>S: draw marks over it
  M-->>App: ready → {marks, unresolved}
  S-->>App: click on a mark → "highlight-click" {id, label, href, …}
  App->>M: update(locations, style) · focus(id)
```

The module only displays; what a click means is the host's. Four lines:

```js
const marks = highlight(viewer, {source, locations: [{id: "kt", label: "Torque constant", href: "/parts/kt", ...where}]});
viewer.addEventListener("highlight-click", (event) => {   // bubbles from the mark; cancelable
  const {id, label, href, location, layer, page, style} = event.detail;
  event.preventDefault();                                  // take the click: an href mark is then not followed
});
```

Each Location may carry an `id`, a `label` (the annotation: the mark's tooltip, and a chip with `style.label`) and an
`href` (the mark becomes a real link, followed when no listener calls `preventDefault()`; `target` is passed on).
Selecting from outside is `update()` and `focus(id)`: the landing page's click-capture demo drives a parameter table
both ways in ten lines on these alone.

`js/` is its own npm package (`source-highlighter`, one framework-free file, no runtime dependencies;
`pdfjs-dist` is an optional peer). A React app calls it from a `useEffect`; RobotParts' static pages import it
directly. Exact Locations need only that file; the approximate quote find loads `vendor/match-quote.js` beside it
on demand (pinned in `js/vendor/VENDOR.json`) and, where it can't, stays exact-only and says so.

**Markdown, raw or rendered.** `{kind: "text"}` shows a markdown file as written. `{kind: "markdown"}` draws it as
Obsidian does, through Zach's [like_obsidian_md_viewer](https://github.com/zacharyyamaoka/like_obsidian_md_viewer) (`mountNote`, read-only,
light), vendored built in `js/like-obsidian/` from a commit of its `main` by `scripts/vendor_like_obsidian.py` (commit
and every file's sha256 in `VENDOR.json` / `manifest.json`); pass `markdown: <module or URL>` to use another copy. It is
drawn in an iframe as tall as the note, so every line is laid out. Locations still count into the markdown: a
`{text}` span or `{note}` anchors on the same text in the rendered note — the k-th place that text occurs in the source
is its k-th place on screen when both count the same; when they don't (the text also sits in a link target or
frontmatter), or it is not shown at all, it is reported, never guessed. A `{quote}` is found in the rendered text.
Static: `render(..., markdown="rendered")`, CLI `--markdown rendered`.

Locations (CONTRACT §2): `{page, box}`, `{html}`, `{text}`, and the best-effort ones —
`{note: {heading, block}}` (a markdown section or `^block` paragraph), `{page, quote}` (a quote on a PDF page),
`{quote}` (a quote anywhere: a reference that kept only its quote) and `{page}` (the whole page, outlined just
inside its edge, never filled). A `{page, box}` or `{page}` may carry the `sha256` of the file it was measured on
(`PageBox(..., sha256=src.sha256)`); on other bytes it is refused, never painted — both forms. A quote is found exactly first (whitespace never counts), then approximately
(approx-string-match through Hypothesis's `matchQuote` scoring, within a fifth of its length); found in two or
more places it is reported as ambiguous, never picked from. Marks of a found quote carry `found: {exact, errors,
text}`. `focus(id)` scrolls the mark to the middle of its own scroll boxes and window, never a parent frame's.
