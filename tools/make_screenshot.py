#!/usr/bin/env python3
"""Render docs/screenshots/demo.png from REAL CatMCP output.

Runs `python main.py --demo` and a live MCP stdio handshake, captures
their actual stdout, and draws it as a terminal screenshot with PIL.
Nothing is mocked: re-run any time to regenerate from the current code.

Requires Pillow (dev-only; the server itself is zero-dependency).
"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots" / "demo.png"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def capture() -> list[str]:
    demo = subprocess.run(
        [sys.executable, "main.py", "--demo"], cwd=ROOT,
        capture_output=True, text=True, check=True,
    ).stdout.rstrip("\n")

    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                    "clientInfo": {"name": "screenshot", "version": "1.0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "get_random_joke", "arguments": {"category": "tech", "seed": 7}}},
    ]
    proc = subprocess.run(
        [sys.executable, "main.py"], cwd=ROOT,
        input="\n".join(json.dumps(r) for r in requests) + "\n",
        capture_output=True, text=True, check=True,
    )
    replies = [json.loads(line) for line in proc.stdout.strip().splitlines()]
    server = replies[0]["result"]["serverInfo"]
    joke = replies[1]["result"]["content"][0]["text"].replace("\n\n", " ")

    lines = ["$ python main.py --demo", ""]
    lines += demo.splitlines()
    lines += [
        "",
        "$ python main.py   # MCP stdio handshake (initialize + tools/call)",
        f'  <- serverInfo: {{"name": "{server["name"]}", "version": "{server["version"]}"}}',
        f'  <- get_random_joke(tech, seed=7): "{joke}"',
    ]
    return lines


def render(lines: list[str]) -> None:
    font = ImageFont.truetype(FONT_PATH, 17)
    title_font = ImageFont.truetype(FONT_BOLD, 16)
    char_w = font.getlength("M")
    line_h = 24
    pad = 28
    title_h = 44
    width = int(max(len(line) for line in lines) * char_w) + pad * 2
    height = title_h + len(lines) * line_h + pad * 2

    img = Image.new("RGB", (width, height), (24, 18, 38))       # deep purple
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, title_h], fill=(43, 30, 68))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        x = pad + i * 26
        draw.ellipse([x, title_h // 2 - 7, x + 14, title_h // 2 + 7], fill=color)
    draw.text((pad + 90, title_h // 2 - 9), "CatMCP 2.0 — demo + MCP handshake (real output)",
              font=title_font, fill=(232, 224, 255))

    y = title_h + pad
    for line in lines:
        if line.startswith("$"):
            color = (140, 255, 190)
        elif line.startswith("  <-"):
            color = (255, 214, 140)
        elif "CatMCP" in line or "/\\_/" in line or "( o.o )" in line:
            color = (216, 180, 255)
        else:
            color = (238, 235, 248)
        draw.text((pad, y), line, font=font, fill=color)
        y += line_h

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print(f"wrote {OUT} ({width}x{height})")


if __name__ == "__main__":
    render(capture())
