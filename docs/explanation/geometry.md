# Geometry — one rule, both forms

The rule the static and the live form both draw by, and how HTML Locations resolve.

<figure markdown>
![A page box drawn on the J60 PDF above, and four html ranges drawn on the archived CubeMars AK80-9 page below, both in the box style](../assets/anchoring.jpg)
<figcaption>Real output of <code>render()</code> on two test fixtures. Top: geometry-anchored, a <code>{page, box}</code> scaled by the page size. Bottom: text-anchored, each <code>{html}</code> Location resolved to a DOM Range and boxed per line.</figcaption>
</figure>

Lengths are in **source units**: PDF points, image pixels, CSS pixels for HTML and text; a render at zoom or
scale `s` multiplies them by `s`.

- page/box → `[x0·W − p, y0·H − p, x1·W + p, y1·H + p]`, clipped to the page (`p` = padding, default 2).
- html/text → one rectangle per line box of the DOM Range (`Range.getClientRects`), padded the same way.
- `box`: an outline `width` thick just outside the rectangle; `underline`: a line under each line of the target, end
  to end (PDF and image: a bar `width` thick just below the padded box; HTML and text: the text's own underline, unbroken
  at descenders); `spotlight` / `blackout`: everything on the page outside the union of rectangles is covered.

<figure markdown>
![The same three Locations on the J60 datasheet drawn in each style: highlight, box, underline, spotlight, blackout](../assets/styles.jpg){ width="640" }
<figcaption>The five styles, same three Locations, defaults only (<code>scripts/build_docs_media.py</code>).</figcaption>
</figure>

- Marks of one style that overlap show one tint, like a highlighter pen; separate layers stack.
- Defaults (`STYLE_DEFAULTS`, the same table in Python and JS, test-enforced): highlight `#ffe600` at 0.45,
  box/underline `#e5322d` 2 units wide, spotlight black at 0.6, blackout black at 1.

HTML Locations resolve in the order CONTRACT §2 fixes — `source_range` → xpath (with a `<tbody>` retry) →
a `text_quote` that matches exactly once — and never by first textual occurrence; a quote that fits two places is
reported as ambiguous, and an xpath that disagrees with the `source_range` is treated as stale. The static form
draws through the same module in Chromium, so both forms share the one resolver. `source_range` is mapped exactly: two marker comments are spliced in at its ends and the
browser's own HTML parser places them (in a detached parse of the same srcdoc), then each end is carried over to
the rendered page as element path + text offset and checked against the decoded source text. A range inside a
tag, attribute, comment, script or style is reported, not guessed.

Archived HTML is shown with no scripts (`sandbox="allow-same-origin"`, never `allow-scripts`), a CSP that blocks
every network fetch, animations paused and media players unpainted, so it never phones home and renders the same
way every time. Before injection its `<script>`s, `<link>`s and every fetching attribute (`src`, `srcset`,
`poster`, `on…`, CSS `url()`) are disabled — tags and attributes only, never text — so a shop page logs nothing
instead of hundreds of blocked-asset errors, and `source_range` stays exact.
