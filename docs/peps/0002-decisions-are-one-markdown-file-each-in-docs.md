---
type: decision
id: "0002"
title: "Decisions are one markdown file each in docs/peps, with Bases frontmatter"
package: source-highlighter
status: accepted
date: 2026-12-10
decided_by: Zach
supersedes:
superseded_by:
related: ["[[0001-the-source-type]]", "[[PROJECT - Source Highlighter]]", "[[C - Architecture Decision Records (ADRs)]]"]
tags: [decision]
---

# 0002 · Decisions are one markdown file each in docs/peps, with Bases frontmatter

## Context
Zach, 2026-12-10 (vault [[PROJECT - Source Highlighter]]): "a folder in each package. one file per
decision, markdown, following like obsidian bases convention so super easy to just like see in
obsidian base … and then like it just increments … in each package we need like an AGENTS.md …
when you are working here you need to be documenting your decisions … these files can use
wikilinks and should to other of the decisions and other packages."

~47 repos already kept `docs/peps/NNNN-slug.md` (ADR-shaped, see
[[C - Architecture Decision Records (ADRs)]]), but with no frontmatter, so no Base could list
them, and no AGENTS.md told an agent to write one.

## Options
1. **Keep `docs/peps/`, add frontmatter + AGENTS.md block (chosen).** Zero renames; every
   existing `see docs/peps/…` WHY pointer and SystemSketch's `test_pep_links.py` keep working.
2. Rename to `decisions/` or `docs/decisions/` (MADR's default). Clearer name, but ~250 files and
   their pointers across ~50 repos and their worktrees move for a word.
3. Keep decisions in the vault only. Loses "the decision travels with the code".

## Decision
Records stay in the repo at `docs/peps/NNNN-slug.md` with Bases frontmatter (`type, id, title,
package, status, date, decided_by, supersedes, superseded_by, related, tags`). The vault sees
every package's folder through `Decisions/<repo>` symlinks (`decisions.py mount`) and lists them
in `Decisions/BASE - Decisions.base`. `AGENTS.md` carries the "Record decisions" block.

## Consequences
- In-repo wikilinks (`[[0001-the-source-type]]`) resolve in Obsidian; on GitHub they show as text.
- Cross-package links use the mount path: `[[Decisions/robot_msgs/0003-hardware-component-contract-v1|robot_msgs 0003]]`.
- Tooling: `~/zach_brain/Settings/Scripts/decisions.py` (`new`, `backfill`, `agents`, `mount`, `check`).
