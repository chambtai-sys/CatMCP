# Getting Started

## Requirements

- Python **≥ 3.10**. That's it — CatMCP 2.0 has zero dependencies
  (the Jules original needed FastMCP + uv; 2.0 re-implemented the
  transport on the standard library).

## Try it without an MCP client

```bash
git clone https://github.com/chambtai-sys/CatMCP.git
cd CatMCP

python main.py --demo          # seeded tour of every tool
python main.py --joke tech     # random joke, optional category
python main.py --fact          # random cat fact
python main.py --name fancy    # classic / fancy / food / tech / spooky
python main.py --mood Whiskers # today's deterministic mood
python main.py --breed Siamese # breed lookup (partial match ok)
python main.py --daily         # joke of the day
```

## Run the MCP server

```bash
python main.py
```

It speaks newline-delimited JSON-RPC 2.0 over stdio. The ASCII logo goes
to stderr so stdout stays pure protocol.

## Connect Claude Desktop

Add to `claude_desktop_config.json` (use your real path), then restart:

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

## Connect Cursor

Settings → Features → MCP → **+ Add New MCP Server**:
Name `CatMCP`, Type `command`,
Command `python /absolute/path/to/CatMCP/main.py`.

## Verify your setup

Ask your client: *"Use CatMCP to tell me a tech joke, then generate a
fancy cat name and check Whiskers' mood."* Or run the test suite:

```bash
python -m unittest -v   # 21 tests incl. a real stdio handshake
```

Next: [[FAQ]] · [[Home]]
