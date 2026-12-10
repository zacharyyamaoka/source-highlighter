# View a reference set

Lens (one reference per page) and Peek (hover a value anywhere), served from a reference set.

<img src="/source-highlighter/showcase/media/viewers/lens.jpg" alt="Lens on a six-reference set, rated power spotlit on the LRS-350 datasheet" loading="lazy">

```bash
uv run source-highlighter view refs.json --port 0
```

Serves on 127.0.0.1, prints the URL, opens no browser. `/` is **Lens**: one Reference full page (`#ref=<id>`),
its stored copy marked (html → snapshot → pdf, or the vault note), ‹ › and ← → through the set, the status pill
and both links up top, and a folding, resizable **Details** panel (status and why, links, the fallback chain with
sizes, the Locations and any that did not resolve). Statuses come from `--statuses` or a `statuses.json` beside
the refs; `--vault DIR` for vault notes. **Peek** embeds the same in any page:

```html
<script type="module" src="http://127.0.0.1:PORT/peek.js" data-refs="http://127.0.0.1:PORT/refs.json"></script>
…rated at <span data-ref="ref-1">9 N·m</span>
```

<img src="/source-highlighter/showcase/media/viewers/peek.jpg" alt="Peek: hovering 349.2 W on a plain page shows a crop of the datasheet at that value" loading="lazy">

Hover shows a crop at the mark with its status; click pins a panel (move by its header, resize by its corner, both
remembered); "Open full" goes to Lens. The server answers CORS only for localhost origins and hands out only the
files the set names; an archived page opened from it runs under a sandbox CSP.
