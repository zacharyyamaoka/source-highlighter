# Reference

Generated from the code's docstrings. `Source` and the selectors are
[source_capture](https://github.com/zacharyyamaoka/source_capture)'s (PEP 0001), re-exported here; their reference lives there.

## CLI

```text
source-highlighter SOURCE --locations L.json --style STYLE --out OUT.png
    [--color --opacity --padding --width --label --page N --scale S --twin shot.jpg --pdf marked.pdf
     --layout-width W --markdown rendered]
source-highlighter check refs.json --out statuses.json [--vault DIR]
source-highlighter view refs.json --port 0 [--statuses statuses.json] [--vault DIR]
```

The first form prints `{"outputs", "marks", "unresolved"}` as JSON; see [Use it](../how-to/use-it.md).

## `render`

::: source_highlighter.render.render

## Geometry types

::: source_highlighter.geometry
    options:
      members: [STYLE_DEFAULTS, STYLES, Style, Rect, Mark, Unresolved, RenderResult, normalize_style]

## `highlight` and `Highlighted` (Source in, Highlighted out)

::: source_highlighter.api

::: source_highlighter.highlighted
