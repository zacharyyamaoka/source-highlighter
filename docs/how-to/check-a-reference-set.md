# Check a reference set

Contract [§6](../explanation/contract.md#6-showing-a-reference-live-first-stored-copy-as-fallback): is each cited source still live?

```bash
uv run source-highlighter check refs.json --out statuses.json
```

```mermaid
flowchart LR
  ref(["Reference<br/>url · stored copies · Locations"]) --> fetch{"fetch once, politely<br/>robots.txt · 1 req/s/host"}
  fetch -->|reachable| same{"same bytes?<br/>file: sha256<br/>page: every html Location resolves,<br/>quote found exactly once"}
  same -->|yes| live(["live"])
  same -->|no| deviated(["deviated + why"])
  fetch -->|unreachable| count{"failures so far<br/>(carried in --out)"}
  count -->|"1–2"| unreach(["unreachable (n of 3)"])
  count -->|"3, spread over days"| dead(["dead"])
  ref -.->|"nothing stored, no exact live match"| linkonly(["link-only"])
  live & deviated & unreach & dead & linkonly --> statuses[("statuses.json<br/>→ Lens and Peek")]
```

Each Reference gets `live` (same sha256; or, for a page, every html Location resolves and the quote is found
exactly once), `deviated` (and why), `unreachable (n of 3)` → `dead` (three failures at least a day apart, carried
in the `--out` file), or `link-only` (nothing stored, no exact live match), with `checked_at` and the live link
the browser highlights itself (`#:~:text=` for HTML, `#page=N&search="<quote>"&phrase=true` for a PDF). Polite: robots.txt and one request per
second per host (rules copied from markdownify's `fetch.py`), one request per URL. `--vault DIR` resolves
`source.vault` notes. Stored paths in refs.json may be absolute or relative to the refs.json.
