# Open a source at a Location, from a plain URL

Contract [§7](../explanation/contract.md#7-open-a-source-at-a-location-with-no-server-added-2026-11-24): one static page, no server.

<img src="/source-highlighter/showcase/media/viewers/open-also.jpg" alt="open.html: the LRS-350-36 rated power boxed, four other values on the same PDF faint, and the &quot;4 other marks&quot; checkbox" loading="lazy">

```text
open.html?src=sources/lrs-350.pdf&where=page%3D2%26text%3D349.2W&label=Rated%20power&url=https%3A%2F%2Fwww.meanwell.com%2FLRS-350-SPEC.PDF
```

One static page, no server: it opens the stored copy, lands on the cited page scrolled to the place, and draws a box
for a page box and a highlight over the quote's words — both when both. `where` takes source_capture compact selectors
(robot_models' `Stated.where` as stored) or a §2 Location as JSON; `quote` adds the source's own words; anything it
cannot place is said in plain words, never guessed. `also=<label>|<place>` (repeatable) draws every other value
cited on the same stored copy faint around the cited one, with a remembered "N other marks" checkbox to hide them;
`refs=<refs.json>&focus=<id>` does the same from a Lens reference set (the focused ref bold, every other ref on the same
file faint).
`embed=1` is the chrome-less preview for an iframe. Put it in an
app with one command (a flat, pinned folder: the module, `source-msgs.js` — the selectors in JS —, `open.*`, Lens,
Peek, pdf.js, `LICENSE`; `VENDOR.json` holds the commit and every file's sha256):

```bash
python3 /home/bam/source-highlighter/scripts/vendor.py --ref main --into /path/to/app/static/source-highlighter
```

`--check <folder>` re-hashes a vendored copy; `--without-pdfjs` leaves pdf.js out (links then pass `pdfjs=`). Lens and
Peek run from the same folder with no server (`lens.html?refs=…`, `peek.js … data-static`; `source-highlighter state`
writes sizes and statuses as a file). From `file://` Chromium needs `--allow-file-access-from-files`; without it the
page says so and offers the stored copy at its page plus the command that serves the folder.
