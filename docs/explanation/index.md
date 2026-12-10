# Explanation

The why behind the package:

- [System](system.md) — the parts and how data flows through them, as one diagram.
- [Domain model](domain-model.md) — the types it speaks, drawn from the code on every build.
- [Contract](contract.md) — what goes in, what comes out, what it refuses: the Location format (§2), styles (§3), the two outputs (§4), references (§5–§7).
- [The `Source` API](source-api.md) — one frozen type, highlights that accumulate, the style picked at draw time.
- [Geometry](geometry.md) — one rule both forms draw by, and how HTML Locations resolve.
- [How the tests measure](tests.md) — measured rectangles and pixels, never presence.
- [Decisions](../peps/index.md) — the forks it took and why.
- [Built on · Used by](graph.md) — where it sits among the other packages.

The [showcase](/source-highlighter/showcase/) is built by `uv run python scripts/build_site.py --gim DIR` into `site/` (committed);
the Pages workflow runs the test suite, writes its results into that page (`scripts/ci_tests_json.py`), stages the live
gallery's files, builds these docs and publishes the page at `/showcase/`.
