# Scope

What this package does, and what it leaves to others. Moved here from the README (Zach, 2026-12-11: "really slim it
down... most of the stuff should be in the documentation"); the docs home includes the marked section.

```mermaid
flowchart LR
    caller["the caller<br/>decides WHAT to mark"] -->|Source + Locations + style| here["source-highlighter<br/>anchors and paints"]
    here -->|PNG · marked PDF · HTML page · ES module overlay| out["the source, highlighted"]
    capture["markdownify capture / source_capture<br/>capture and store sources"] -.->|Source| caller
    describe["the describing step<br/>'this value' to a Location"] -.->|Location| caller
```

<!-- --8<-- [start:scope] -->
**In scope:**

- **The standard viewers** (`open.html`, Lens, Peek), the ES module and `.show()`, ready to drop into any site,
  shadcn-style via `scripts/vendor.py`.
- Anchoring a Location on a source: exactly those characters or that box, or a refusal that says why.
- Painting it in one of the five styles.
- Two output forms: static (PNG / marked PDF / HTML page) and live (the ES module).

**Out of scope, and where to look instead:**

- **Deciding *what* to mark.** The caller does that: [datasheet-extractor](https://github.com/zacharyyamaoka/datasheet-extractor) or [markdownify](https://github.com/zacharyyamaoka/markdownify).
- **Capturing and storing sources.** Use `markdownify capture`; `Source.capture()` only calls it.
- **A full document-management *app*** around the viewers: a library of sources, search across them, editing. The
  viewers ship here; the app that lists and manages sources is yours, built around them the way
  [robotparts.dev](https://robotparts.dev)'s datasheet pages and the blackbox_agent dashboard's Sources do.
- **Turning "this value" into a Location.** That is the describing step below this package (contract §2).
- **The `Source` type and the selectors.** They live in [source_capture](https://github.com/zacharyyamaoka/source_capture) ("Raw in, Source out", PEP 0001), re-exported here; `Highlighted` and `highlight()` are this package's ("Source in, Highlighted out").
<!-- --8<-- [end:scope] -->
