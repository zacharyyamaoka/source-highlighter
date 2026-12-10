"""Highlighted — a Source + locations + style: the highlighter's three inputs as one value (PEP 0001 §5).

W3C Web Annotation calls this a SpecificResource (a source, its selectors, a style class). It is plain data; drawing
it is `api.save()` / `api.show()`, imported only when `.save()` / `.show()` is called.

WHY it lives here, not beside Source (Zach, 2026-12-10): "Highlighting and stuff is something you build on top of the
Source: Source in, HighlightedSource out ... keep Source super minimal." Source and the selectors are source_capture's;
this type moved here from source_msgs (archived) on 2026-12-10, with its "style at show time, highlights accumulate"
behaviour (source_msgs 8ea1198) unchanged.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from source_capture.selectors import SELECTORS, Unconvertible, as_selector

if TYPE_CHECKING:
    from source_capture import Source

_STYLE_KEYS = ("color", "opacity", "padding", "width", "label")
# WHY not "width": at .save()/.show() time `width=` already means the page width an HTML/text source is laid out at
# (render()'s option); a stroke width there goes in the style dict: .show({"name": "box", "width": 3}).
_RENDER_TIME_STYLE_KEYS = ("color", "opacity", "padding", "label")


def _split_style_options(options: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    style = {key: value for key, value in options.items() if key in _RENDER_TIME_STYLE_KEYS}
    return style, {key: value for key, value in options.items() if key not in _RENDER_TIME_STYLE_KEYS}


def _freeze_style(style: Any, options: Mapping[str, Any]) -> tuple[tuple[str, Any], ...]:
    spec = {"name": style} if isinstance(style, str) or style is None else dict(style)
    spec["name"] = spec.get("name") or spec.get("style") or "highlight"
    spec.pop("style", None)
    for key, value in options.items():
        if key not in _STYLE_KEYS:
            raise TypeError(f"unknown style option {key!r} (expected {', '.join(_STYLE_KEYS)})")
        spec[key] = value
    return tuple((key, value) for key, value in spec.items() if value is not None)


def _freeze_locations(locations: Any) -> tuple[Any, ...]:
    if locations is None:
        return ()
    if isinstance(locations, (str, dict, *SELECTORS)):
        locations = [locations]
    return tuple(as_selector(location) for location in locations)


def _location_key(location: Any) -> Any:
    if isinstance(location, dict):
        return json.dumps(location, sort_keys=True, default=str)
    return location.compact()


@dataclass(frozen=True, eq=False)
class Layer:
    """Locations drawn in one style."""

    locations: tuple[Any, ...]
    style: tuple[tuple[str, Any], ...]

    @property
    def style_dict(self) -> dict[str, Any]:
        return dict(self.style)


@dataclass(frozen=True, eq=False)
class Highlighted:
    source: Source
    layers: tuple[Layer, ...]

    @classmethod
    def of(cls, source: Source, locations: Any, style: Any = "highlight", **style_options: Any) -> Highlighted:
        style = "highlight" if style is None else style
        if isinstance(locations, dict) and "layers" in locations:
            layers = tuple(Layer(_freeze_locations(layer.get("locations")), _freeze_style(layer.get("style", style), style_options))
                           for layer in locations["layers"])
        elif isinstance(locations, dict) and "locations" in locations and not isinstance(locations.get("locations"), dict):
            layers = (Layer(_freeze_locations(locations["locations"]), _freeze_style(locations.get("style", style), style_options)),)
        else:
            layers = (Layer(_freeze_locations(locations), _freeze_style(style, style_options)),)
        return cls(source, layers)

    def contract_layers(self, kind: str | None = None) -> tuple[list[dict], list[tuple[int, int, Any, str]]]:
        """The CONTRACT §2 form the highlighter draws: [{locations, style}] layers, and every location that cannot
        address this source as (layer, index, location, reason) — for the caller to report, never to drop.
        `kind` overrides the source's kind ('image' when an HTML page is drawn on its snapshot)."""
        kind = kind or self.source.kind
        text: str | None = None
        layers, unconvertible = [], []
        for layer_index, layer in enumerate(self.layers):
            dicts = []
            for index, location in enumerate(layer.locations):
                if isinstance(location, dict):
                    dicts.append(location)
                    continue
                try:
                    if text is None and kind == "text" and self.source.is_saved:
                        text = self.source.text()
                    dicts.append(location.to_location(kind, text))
                except Unconvertible as error:
                    unconvertible.append((layer_index, index, location.compact(), str(error)))
            layers.append({"locations": dicts, "style": layer.style_dict})
        return layers, unconvertible

    @property
    def geometry_only(self) -> bool:
        """Every location is geometry-anchored (PageBox, Page, or a page/box dict): it can be drawn on a picture of
        the source — an HTML page's capture-time snapshot — with no text to anchor in."""
        locations = [location for layer in self.layers for location in layer.locations]
        return bool(locations) and all(
            location.get("page") is not None and not ({"html", "text", "quote", "note"} & set(location))
            if isinstance(location, dict) else location.anchor == "geometry"
            for location in locations
        )

    def highlight(self, locations: Any, style: str | Mapping[str, Any] | None = None, **style_options: Any) -> Highlighted:
        """These highlights plus more — `source_highlighter.highlight(self, locations)`; this value is unchanged."""
        from .api import highlight

        return highlight(self, locations, style, **style_options)

    def restyled(self, style: str | Mapping[str, Any] | None = None, **style_options: Any) -> Highlighted:
        """The same highlights in another style — a new value. A style replaces each layer's (its label is kept);
        options (color=, opacity=, …) are merged over each layer's style."""
        if style is None and not style_options:
            return self
        layers = []
        for layer in self.layers:
            if style is None:
                spec = {**layer.style_dict, **style_options}
            else:
                spec = {name: value for name, value in layer.style if name == "label"}
                spec.update({"name": style} if isinstance(style, str) else dict(style))
                spec.update(style_options)
            layers.append(Layer(layer.locations, _freeze_style(spec, {})))
        return Highlighted(self.source, tuple(layers))

    def save(self, path: str | Path, style: str | Mapping[str, Any] | None = None, **options: Any):
        """Draw it into `path` (.png/.jpg/.webp; .pdf for a PDF; .html for text) — always headless. A style given
        here (and color=, opacity=, padding=, label=) is used for this drawing only. Returns the highlighter's
        RenderResult (outputs, marks, unresolved)."""
        from .api import save

        style_options, render_options = _split_style_options(options)
        return save(self.restyled(style, **style_options), path, **render_options)

    def show(self, style: str | Mapping[str, Any] | None = None, *, backend: str | None = None, **options: Any) -> Path:
        """Draw it and open it, matplotlib-style: the browser (never raised over your window), inline in a notebook,
        or nothing at all (backend 'none', $SOURCE_HIGHLIGHTER_BACKEND=none, no display, or under pytest).
        Returns the page it wrote.

        WHY style here (Zach, 2026-12-10): "you set the style when you show it, the highlights remain the same" —
        `src.highlight(a).highlight(b).show("spotlight")`; the same Highlighted can be shown as a box next.
        """
        from .api import show

        style_options, render_options = _split_style_options(options)
        return show(self.restyled(style, **style_options), backend=backend, **render_options)

    def _repr_png_(self) -> bytes:
        from .api import png_bytes

        return png_bytes(self)

    def __repr__(self) -> str:
        counts = ", ".join(f"{len(layer.locations)} in {layer.style_dict['name']}" for layer in self.layers)
        return f"Highlighted({self.source.kind} {self.source.title or self.source.origin!r}: {counts})"


def accumulate(highlighted: Highlighted, locations: Any, style: Any = None, **style_options: Any) -> Highlighted:
    """`highlighted` plus more locations — a new value; the given one is unchanged.

    WHY (Zach, 2026-12-10): highlights are batched or added again later and "it just accumulates them properly".
    Locations in a style already present join that layer (an exact duplicate, by its compact form, is dropped);
    a new style becomes a new layer, drawn on top. No style means the default "highlight" layer — the style to draw
    with is chosen at `.show(style)` / `.save(path, style)`.
    """
    added = Highlighted.of(highlighted.source, locations, style, **style_options)
    layers = list(highlighted.layers)
    for new_layer in added.layers:
        match = next((index for index, layer in enumerate(layers) if layer.style == new_layer.style), None)
        if match is None:
            layers.append(new_layer)
            continue
        seen = {_location_key(location) for location in layers[match].locations}
        fresh = []
        for location in new_layer.locations:
            key = _location_key(location)
            if key not in seen:
                seen.add(key)
                fresh.append(location)
        layers[match] = Layer(layers[match].locations + tuple(fresh), layers[match].style)
    return Highlighted(highlighted.source, tuple(layers))
