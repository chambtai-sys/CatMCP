# Changelog

## [2.0.0] — 2026-12-24 · Project P.J rescue #10 🖐😌

Peace, Jules. CatMCP rescued: same repo, Jules' history and jokes preserved.

### Added
- Tools: `daily_cat_joke` (deterministic joke of the day), `get_cat_fact`
  (20 facts), `list_breeds` + `get_breed_info` (12 breeds),
  `generate_cat_name` (classic/fancy/food/tech/spooky), `cat_mood`
  (deterministic daily mood oracle).
- Resource `facts://all`.
- Optional `seed` argument on `get_random_joke`, `get_cat_fact` and
  `generate_cat_name` for reproducible results.
- Demo CLI: `--demo`, `--joke`, `--fact`, `--name`, `--mood`, `--breed`,
  `--daily`, `--version`.
- 21-test unittest suite (incl. end-to-end stdio handshake), CI workflow,
  wiki (Home / Getting Started / FAQ), CONTRIBUTING, real demo screenshot.

### Changed
- Transport re-implemented on the Python standard library alone
  (newline-delimited JSON-RPC 2.0 over stdio). **Zero dependencies** —
  FastMCP/`mcp` no longer required; Python ≥ 3.10 (was ≥ 3.12 + uv).
- `tell_cat_joke` returns plain MCP-shaped message dicts instead of
  `mcp.types.PromptMessage` objects (same text, same CatComedian).
- Tool errors (e.g. unknown category) return MCP `isError` results
  instead of raising through the transport; the Python functions still
  raise `ValueError` exactly as before.
- ASCII logo updated to 2.0 (still stderr-only).

### Preserved from the Jules original (July 2026)
- All 24 jokes verbatim, ids 1–24, categories tech/classic/puns/silly/work.
- Tools `get_random_joke`, `list_categories`, `search_jokes`.
- Resources `jokes://all`, `jokes://categories`, `jokes://random`.
- Prompt `tell_cat_joke` and the CatComedian persona.
- MIT license, © Perseu.

## [0.1.0] — 2026-07-14

- Original release by Jules (Google Labs): FastMCP server with 24 jokes,
  3 tools, 3 resources, 1 prompt, 11 pytest tests, ASCII logo, MIT license
  (commit `5e37f58`, merged in PR #1).
