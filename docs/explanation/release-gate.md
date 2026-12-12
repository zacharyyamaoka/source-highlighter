# Release gate

```mermaid
flowchart LR
  promise["a promise<br/>(a row of the table below)"] --> test["one test in<br/>tests/test_api.py"]
  test --> suite["the full suite<br/>real fixtures · no internet · headless"]
  suite --> gate(["release gate: green suite<br/>before a tag (v0.2)"])
```

<!-- Moved from the README's ## Release gate (2026-12-10, package standard). -->
Every promise above is one test in [`tests/test_api.py`](https://github.com/zacharyyamaoka/source-highlighter/blob/main/tests/test_api.py) (21 tests), on real fixtures, no internet,
headless only. Full suite: **281 passed** (twice, 2026-12-10, tag `v0.2`).

| Promise | Test (`tests/test_api.py::…`) |
|---|---|
| `highlight()` takes a Source, path or URL (link only) | `test_highlight_turns_a_source_a_path_or_a_url_into_a_highlighted` |
| `highlight(highlighted, more)` accumulates, immutable | `test_highlight_accumulates_onto_a_highlighted_and_leaves_it_unchanged` |
| chained methods = the function | `test_chained_methods_are_the_function` |
| selector = compact string = §2 dict | `test_a_selector_its_compact_string_and_its_dict_draw_the_same_marks` |
| `Source` + selectors re-exported | `test_source_and_the_eight_selectors_are_source_captures` |
| style chosen at `.save()`, value unchanged | `test_style_is_chosen_at_save_and_the_value_is_unchanged` |
| the five styles each draw | `test_the_five_styles_each_draw_a_distinct_picture` |
| PDF → PNG per page / vector PDF | `test_pdf_saves_a_png_per_marked_page_or_a_vector_marked_pdf` |
| image → same-size image | `test_an_image_saves_as_an_image_of_the_same_size` |
| HTML → PNG via headless Chromium | `test_an_html_page_saves_as_a_png_laid_out_by_headless_chromium` |
| text → self-contained `.html` | `test_text_saves_as_a_self_contained_html_page` |
| unplaceable → `unresolved` with why | `test_what_cannot_be_placed_is_reported_with_why_never_guessed` |
| `.show()` writes a page, opens nothing headless | `test_show_writes_a_page_and_opens_nothing_when_headless` |
| `render()` from §2 dicts / JSON / Source | `test_render_draws_a_file_from_contract_locations` |
| CLI draw | `test_cli_draws_and_prints_outputs_marks_and_unresolved` |
| CLI `check` | `test_cli_check_writes_a_status_per_reference` |
| CLI `view` | `test_cli_view_serves_lens_on_localhost_and_opens_no_browser` |
| CLI `state` | `test_cli_state_writes_sizes_and_statuses_with_no_machine_paths` |
| ES module `highlight()` | `test_es_module_highlight_draws_marks_and_reports_unresolved` |
| `scripts/vendor.py` | `test_vendor_copies_the_viewers_pinned_by_sha256` |
| `open.html?src=&where=` | `test_open_html_marks_the_cited_place_from_a_plain_url` |

Rerun (needs `pnpm --dir js install` and `playwright install chromium` once):

```bash
uv run --directory /home/bam/source-highlighter pytest -q
```
