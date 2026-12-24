# FAQ

## What is CatMCP?

A Model Context Protocol server that gives LLM clients cat jokes — plus
facts, breed info, generated names, a daily joke and a mood oracle.
Originally built with Jules in July 2026; rescued as 2.0 by Project P.J
(Peace, Jules 🖐😌).

## Do I need to install anything?

No. Python ≥ 3.10 and `python main.py`. Version 2.0 dropped the
FastMCP/`mcp` dependencies and speaks MCP's stdio transport
(newline-delimited JSON-RPC 2.0) using only the standard library.

## Which tools are original and which are new?

Original (Jules): `get_random_joke`, `list_categories`, `search_jokes`,
resources `jokes://all`, `jokes://categories`, `jokes://random`, and the
`tell_cat_joke` prompt. New in 2.0: `daily_cat_joke`, `get_cat_fact`,
`list_breeds`, `get_breed_info`, `generate_cat_name`, `cat_mood`, and the
`facts://all` resource. All 24 original jokes are preserved verbatim.

## What does the `seed` argument do?

It makes random tools reproducible: `get_random_joke` with
`{"category": "tech", "seed": 7}` always returns the same joke. Handy
for tests, demos and screenshots. `daily_cat_joke` and `cat_mood` are
deterministic by date instead — same day, same result, for everyone.

## Why is there a cat logo in my client's logs?

The ASCII logo is written to **stderr** on startup, exactly as in Jules'
original, so it can never corrupt the JSON-RPC stream on stdout. Most
clients show stderr in their MCP logs — that's expected and harmless.

## A tool returned an error about a category/breed/style. Why?

Unknown values return a helpful MCP `isError` result listing the valid
choices instead of crashing the server. Categories: `tech`, `classic`,
`puns`, `silly`, `work`. Name styles: `classic`, `fancy`, `food`,
`tech`, `spooky`. Breed lookup accepts partial matches (`maine` →
Maine Coon).

## Can I add my own jokes?

Yes! Append to `JOKES` in `main.py` with the next `id` — see
[CONTRIBUTING](https://github.com/chambtai-sys/CatMCP/blob/main/CONTRIBUTING.md).
Please don't edit Jules' original 24; they're part of the rescue.

## How do I run the tests?

```bash
python -m unittest -v   # or: pytest
```

21 tests, including an end-to-end handshake that spawns the real server
and speaks MCP over stdio.

[[Home]] · [[Getting Started]]
