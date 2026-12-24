# Contributing to CatMCP 🐱

Thanks for stopping by! CatMCP is a Project P.J rescue of a Jules-built
project (Peace, Jules 🖐😌), so contributions that keep its spirit —
small, playful, dependency-free — are very welcome.

## Ground rules

- **Zero dependencies.** The server is pure Python ≥ 3.10 stdlib. Please
  don't add packages; if it can't be done with the stdlib, open an issue
  first.
- **Preserve the originals.** Jules' 24 jokes (ids 1–24), the original
  tool/resource/prompt names, and the CatComedian persona stay as they
  are. New jokes/facts/breeds/names are great — append, don't rewrite.
- **stdout is sacred.** In server mode, stdout carries JSON-RPC only.
  Anything human-facing goes to stderr or behind a CLI flag.

## Development

```bash
git clone https://github.com/chambtai-sys/CatMCP.git
cd CatMCP
python main.py --demo        # see everything work
python -m unittest -v        # 21 tests, no install needed
```

## Adding content

- **Joke:** append to `JOKES` in `main.py` with the next `id` and an
  existing category (`tech`, `classic`, `puns`, `silly`, `work`) — or
  propose a new category in your PR description.
- **Fact / breed / name / mood:** append to `FACTS`, `BREEDS`,
  `NAME_STYLES` or `MOODS`. Keep facts accurate and moods kind.
- **Tool:** add a function, register it in `TOOLS` with a description and
  input schema, document it in the README table, and add tests.

## Pull requests

1. Keep PRs small and focused.
2. Add or update tests; `python -m unittest` must pass.
3. Update `CHANGELOG.md` under an "Unreleased" heading.
4. Be kind — to humans, cats, and the memory of Jules. 🖐😌
