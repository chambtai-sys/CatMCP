# CatMCP 🐱

```text
   /\_/\
  ( o.o )   CatMCP 2.0
   > ^ <
  /     \
 |       |
  \__/\__/
```

**CatMCP** is a playful [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that serves cat jokes — plus, new in 2.0, cat facts, breed lookup, a name generator, a daily joke and a mood oracle — to LLM clients like Claude Desktop and Cursor.

Zero dependencies: pure Python ≥ 3.10 standard library, speaking newline-delimited JSON-RPC 2.0 over stdio (the MCP stdio transport). Nothing to install, nothing to break.

![CatMCP demo tour — real terminal output](docs/screenshots/demo.png)

*Real output of `python main.py --demo` (seeded, so it reproduces exactly).*

## 🖐😌 Project P.J rescue #10 — Peace, Jules

CatMCP was originally built in **July 2026 with Jules**, Google Labs' coding agent (commit `5e37f58`, *"feat: implement CatMCP server with rich documentation, ASCII logo, and MIT license"*, merged via PR #1). Jules is shutting down at the end of 2026, so **Project P.J** rescues his projects one by one: same repo, history preserved, Jules credited, shipped as 2.0.

This 2.0 rescue keeps **every one of Jules' 24 jokes verbatim**, his three tools, his three `jokes://` resources and his `tell_cat_joke` CatComedian prompt — and builds on them. Peace, Jules. 🖐😌

## ✨ What's new in 2.0

- **6 new tools** (9 total): `daily_cat_joke`, `get_cat_fact`, `list_breeds`, `get_breed_info`, `generate_cat_name`, `cat_mood`
- **New resource** `facts://all` (20 cat facts as JSON)
- **Zero dependencies** — the FastMCP transport was re-implemented on the stdlib; `python main.py` just runs
- **Seeded randomness** — pass `seed` to joke/fact/name tools for reproducible results
- **Demo CLI** — try everything without an MCP client: `python main.py --demo`
- **21 tests** (unittest, also pytest-compatible), including a full stdio handshake against a real subprocess, plus CI

## 🚀 Quick start

```bash
git clone https://github.com/chambtai-sys/CatMCP.git
cd CatMCP

python main.py --demo        # tour of every tool
python main.py --joke tech   # one joke (optional category)
python main.py --fact        # a cat fact
python main.py --name fancy  # generate a name (classic/fancy/food/tech/spooky)
python main.py --mood Whiskers
python main.py --breed "Maine Coon"
python main.py --daily       # today's joke

python main.py               # run the MCP server on stdio
```

## 🛠️ MCP capabilities

### Tools

| Tool | Arguments | What it does |
|---|---|---|
| `get_random_joke` | `category?`, `seed?` | Random joke from 24, in `tech`/`classic`/`puns`/`silly`/`work` |
| `list_categories` | — | The five joke categories |
| `search_jokes` | `keyword` | Case-insensitive search over setups, punchlines, categories |
| `daily_cat_joke` 🆕 | `date?` | Deterministic joke of the day (ISO date) |
| `get_cat_fact` 🆕 | `seed?` | One of 20 cat facts |
| `list_breeds` 🆕 | — | The 12 breeds CatMCP knows |
| `get_breed_info` 🆕 | `breed` | Origin, coat, temperament, size (partial match ok) |
| `generate_cat_name` 🆕 | `style?`, `seed?` | classic / fancy / food / tech / spooky names |
| `cat_mood` 🆕 | `name?`, `date?` | Deterministic daily mood oracle for a named cat |

### Resources

| URI | Contents |
|---|---|
| `jokes://all` | Complete joke database (JSON) |
| `jokes://categories` | Category counts (JSON) |
| `jokes://random` | A dynamic random joke (plain text) |
| `facts://all` 🆕 | All 20 cat facts (JSON) |

### Prompts

- **`tell_cat_joke(category?, tone?)`** — Jules' original: turns the LLM into **CatComedian**, a theatrical cat-joke stand-up in your chosen tone.

## ⚙️ Host configuration

### Claude Desktop

Add to `claude_desktop_config.json` (use your real path):

```json
{
  "mcpServers": {
    "catmcp": {
      "command": "python",
      "args": ["/absolute/path/to/CatMCP/main.py"]
    }
  }
}
```

### Cursor

Settings → Features → MCP → **+ Add New MCP Server**: Name `CatMCP`, Type `command`, Command `python /absolute/path/to/CatMCP/main.py`.

> The ASCII logo is written to **stderr**, never stdout, so it can't corrupt the JSON-RPC stream — a detail kept from Jules' original.

## 🧪 Testing

```bash
python -m unittest -v     # 21 tests, no dependencies
# or: pytest
```

Coverage includes the original behaviours, the 2.0 tools, protocol handling (`initialize`, `tools/list`, `tools/call`, resources, prompts, error codes) and an end-to-end stdio handshake.

## 📚 Wiki

[Home](https://github.com/chambtai-sys/CatMCP/wiki) · [Getting Started](https://github.com/chambtai-sys/CatMCP/wiki/Getting-Started) · [FAQ](https://github.com/chambtai-sys/CatMCP/wiki/FAQ)

## 📄 License

[MIT](LICENSE) — © 2026 Perseu. Originally built with Jules 🖐😌; rescued and expanded by PawOps 🐾 (Squid 🦑 + Pika 🐱) for Project P.J.
