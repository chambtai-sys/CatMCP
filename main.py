#!/usr/bin/env python3
"""CatMCP 2.0 — an MCP server for cat jokes, facts, breeds, names and moods.

Project P.J rescue #10. The original CatMCP (July 2026) was built with
Jules (Google Labs' coding agent): 24 categorized jokes, three tools,
three ``jokes://`` resources and the ``tell_cat_joke`` prompt, served via
FastMCP. Version 2.0 preserves every joke, tool name, resource URI and
prompt from that original, re-implements the transport on the Python
standard library alone (newline-delimited JSON-RPC 2.0 over stdio, the
MCP stdio transport), and adds cat facts, breed lookup, a name generator,
a deterministic mood oracle, a daily joke and a demo CLI.

No third-party dependencies. Python >= 3.10.

Usage:
    python main.py            # run the MCP server on stdio
    python main.py --demo     # print a tour of every tool (no MCP client)
    python main.py --joke tech
    python main.py --fact / --name fancy / --mood Whiskers / --breed Siamese
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import random
import sys
from typing import Any, Dict, List, Optional

__version__ = "2.0.0"
SERVER_NAME = "CatMCP"
PROTOCOL_VERSION = "2024-11-05"

ASCII_LOGO = r"""
   /\_/\
  ( o.o )   CatMCP 2.0
   > ^ <
  /     \
 |       |
  \__/\__/
  Cat jokes, facts, breeds, names & moods — over MCP!
"""

# ---------------------------------------------------------------------------
# Data. The 24 jokes below are preserved verbatim from the Jules original.
# ---------------------------------------------------------------------------
JOKES: List[Dict[str, Any]] = [{'category': 'tech',
  'id': 1,
  'punchline': 'To keep an eye on the mouse!',
  'setup': 'Why did the cat sit on the computer?'},
 {'category': 'classic',
  'id': 2,
  'punchline': 'Purr-ple!',
  'setup': "What is a cat's favorite color?"},
 {'category': 'puns',
  'id': 3,
  'punchline': 'A meow-ntain!',
  'setup': 'What do you call a pile of kittens?'},
 {'category': 'tech',
  'id': 4,
  'punchline': 'It wanted to make a cat-py!',
  'setup': 'Why was the cat sitting on the scanner?'},
 {'category': 'work',
  'id': 5,
  'punchline': 'An alley cat!',
  'setup': 'What do you call a cat that can bowl?'},
 {'category': 'tech',
  'id': 6,
  'punchline': 'Claw-d services!',
  'setup': "What is a cat's favorite software?"},
 {'category': 'classic',
  'id': 7,
  'punchline': "It was the chicken's day off!",
  'setup': 'Why did the cat cross the road?'},
 {'category': 'classic',
  'id': 8,
  'punchline': 'Mice Krispies!',
  'setup': "What is a cat's favorite cereal?"},
 {'category': 'puns',
  'id': 9,
  'punchline': "You've got to be kitten me!",
  'setup': 'What did the cat say when it lost its toy?'},
 {'category': 'silly',
  'id': 10,
  'punchline': 'With claw-polish!',
  'setup': 'How do cats paint their claws?'},
 {'category': 'classic',
  'id': 11,
  'punchline': 'Three Blind Mice!',
  'setup': "What is a cat's favorite song?"},
 {'category': 'silly',
  'id': 12,
  'punchline': 'Because they only have one tail!',
  'setup': 'Why do cats make terrible storytellers?'},
 {'category': 'work',
  'id': 13,
  'punchline': 'His-tory!',
  'setup': "What is a cat's favorite school subject?"},
 {'category': 'tech',
  'id': 14,
  'punchline': 'They keep getting distracted by the mouse on the screen!',
  'setup': 'Why are cats so bad at video games?'},
 {'category': 'puns',
  'id': 15,
  'punchline': 'A magic-claw-n!',
  'setup': 'What do you call a cat that is a magician?'},
 {'category': 'silly',
  'id': 16,
  'punchline': 'Mice-cream cones!',
  'setup': 'What do cats like to eat on hot days?'},
 {'category': 'work',
  'id': 17,
  'punchline': 'I got a purr-fect score!',
  'setup': 'What did the cat say when it got graded?'},
 {'category': 'puns',
  'id': 18,
  'punchline': 'Too many cheetahs!',
  'setup': "Why don't cats play poker in the jungle?"},
 {'category': 'silly',
  'id': 19,
  'punchline': 'Buy one, get one furry!',
  'setup': "What is a cat's favorite discount?"},
 {'category': 'puns',
  'id': 20,
  'punchline': 'I am completely fur-plexed!',
  'setup': 'What did the cat say when it got confused?'},
 {'category': 'tech',
  'id': 21,
  'punchline': 'SELECT * FROM cats WHERE tail_wag = True;',
  'setup': 'How does a cat write a database query?'},
 {'category': 'work',
  'id': 22,
  'punchline': 'To become a purr-geon!',
  'setup': 'Why did the cat go to medical school?'},
 {'category': 'puns',
  'id': 23,
  'punchline': 'They throw a hiss-ty fit!',
  'setup': 'What do cats do when they are mad?'},
 {'category': 'classic',
  'id': 24,
  'punchline': 'They are natural meow-sicians!',
  'setup': 'Why are cats so good at singing?'}]

FACTS: List[str] = [
    "A group of cats is called a clowder; a group of kittens is a kindle.",
    "Cats have five toes on their front paws but only four on their back paws.",
    "A cat's nose print is unique, much like a human fingerprint.",
    "Cats sleep for roughly 70% of their lives.",
    "A house cat can run at speeds of around 48 km/h (30 mph) over short distances.",
    "Cats have a specialized collarbone that lets them always land on their feet.",
    "The oldest known pet cat was found in a 9,500-year-old grave on Cyprus.",
    "Cats cannot taste sweetness; they lack the taste receptors for it.",
    "A cat's purr vibrates at 25-150 Hz, a range linked to healing in other animals.",
    "Cats have 32 muscles in each ear and can rotate them 180 degrees.",
    "A cat's whiskers are roughly as wide as its body, helping it judge gaps.",
    "Cats spend up to a third of their waking hours grooming.",
    "The first cat in space was a French cat named Felicette, in 1963.",
    "Cats have a third eyelid called a haw, or nictitating membrane.",
    "A cat's brain is about 90% similar to a human's in structure.",
    "Cats make over 100 different sounds; dogs make about 10.",
    "An adult cat has 30 teeth; kittens have 26 baby teeth.",
    "Cats can jump up to six times their body length in one leap.",
    "A cat's field of vision is about 200 degrees, wider than a human's 180.",
    "The record for the longest cat ever measured is over 120 cm (48.5 in).",
]

BREEDS: Dict[str, Dict[str, str]] = {
    "Siamese": {"origin": "Thailand", "coat": "short, pointed", "temperament": "vocal, social, affectionate", "size": "medium"},
    "Maine Coon": {"origin": "United States (Maine)", "coat": "long, shaggy", "temperament": "gentle, playful, dog-like", "size": "large"},
    "British Shorthair": {"origin": "United Kingdom", "coat": "short, dense", "temperament": "calm, easygoing, loyal", "size": "medium-large"},
    "Sphynx": {"origin": "Canada", "coat": "hairless", "temperament": "energetic, attention-seeking, warm", "size": "medium"},
    "Persian": {"origin": "Iran (Persia)", "coat": "long, flowing", "temperament": "quiet, sweet, sedentary", "size": "medium-large"},
    "Bengal": {"origin": "United States", "coat": "short, spotted/rosetted", "temperament": "active, curious, athletic", "size": "large"},
    "Ragdoll": {"origin": "United States (California)", "coat": "semi-long, pointed", "temperament": "docile, floppy, affectionate", "size": "large"},
    "Scottish Fold": {"origin": "Scotland", "coat": "short or long, folded ears", "temperament": "sweet, adaptable, quiet", "size": "medium"},
    "Russian Blue": {"origin": "Russia", "coat": "short, silvery blue", "temperament": "shy, gentle, intelligent", "size": "medium"},
    "Abyssinian": {"origin": "Ethiopia (Abyssinia)", "coat": "short, ticked", "temperament": "playful, curious, people-oriented", "size": "medium"},
    "Norwegian Forest Cat": {"origin": "Norway", "coat": "long, water-resistant double coat", "temperament": "independent, friendly, climber", "size": "large"},
    "Domestic Shorthair": {"origin": "worldwide", "coat": "short, every color", "temperament": "varies — the classic house cat", "size": "medium"},
}

NAME_STYLES: Dict[str, List[str]] = {
    "classic": ["Whiskers", "Mittens", "Shadow", "Smokey", "Tiger", "Felix", "Oliver", "Luna", "Simba", "Cleo"],
    "fancy": ["Sir Pouncealot", "Duchess Fluffington", "Baron von Whiskers", "Princess Pawline", "Lord Meowington", "Countess Clawdia", "Sir Hiss", "Madame Purrlot"],
    "food": ["Mochi", "Biscuit", "Pepper", "Waffles", "Pickles", "Nacho", "Oreo", "Pumpkin", "Tofu", "Muffin"],
    "tech": ["Pixel", "Kernel", "Cache", "Router", "Byte", "Glitch", "Sudo", "Proxy", "Null", "Captcha"],
    "spooky": ["Binx", "Salem", "Midnight", "Hex", "Omen", "Crypt", "Vesper", "Nocturne"],
}

MOODS: List[Dict[str, str]] = [
    {"mood": "Zoomies", "advice": "Clear the hallway. A 3 a.m. sprint is being scheduled."},
    {"mood": "Loaf mode", "advice": "Paws tucked, world ignored. Do not disturb the loaf."},
    {"mood": "Regal disdain", "advice": "You are being judged. Offer tribute (treats) and bow."},
    {"mood": "Cuddle bug", "advice": "Lap required immediately. Cancel your plans; you are furniture now."},
    {"mood": "Box enthusiast", "advice": "The expensive bed is irrelevant. The cardboard box is home."},
    {"mood": "Hunter", "advice": "Something invisible must be stalked. It is probably your ankle."},
    {"mood": "Sunbeam worshipper", "advice": "Follow the warm patch of floor. Productivity can wait."},
    {"mood": "Chaos gremlin", "advice": "Objects on shelves are in danger. Gravity will be tested."},
]

# ---------------------------------------------------------------------------
# Tools (original three preserved, five new in 2.0)
# ---------------------------------------------------------------------------

def list_categories() -> List[str]:
    """Get a sorted list of all available cat joke categories."""
    return sorted({joke["category"] for joke in JOKES})


def get_random_joke(category: Optional[str] = None, seed: Optional[int] = None) -> str:
    """Retrieve a random cat joke, optionally filtered by category.

    Raises ValueError for an unknown category (as the original did).
    ``seed`` (new in 2.0) makes the choice reproducible.
    """
    if category:
        normalized = category.strip().lower()
        pool = [j for j in JOKES if j["category"] == normalized]
        if not pool:
            raise ValueError(
                f"Category '{category}' not found. Choose from: {', '.join(list_categories())}"
            )
    else:
        pool = JOKES
    joke = random.Random(seed).choice(pool) if seed is not None else random.choice(pool)
    return f"{joke['setup']}\n\n{joke['punchline']}"


def search_jokes(keyword: str) -> List[str]:
    """Case-insensitive search across joke setups, punchlines and categories."""
    needle = keyword.strip().lower()
    if not needle:
        return []
    return [
        f"[{j['category'].upper()}] {j['setup']} -> {j['punchline']}"
        for j in JOKES
        if needle in j["setup"].lower()
        or needle in j["punchline"].lower()
        or needle in j["category"].lower()
    ]


def daily_cat_joke(date: Optional[str] = None) -> str:
    """The joke of the day — deterministic for a given ISO date (YYYY-MM-DD)."""
    day = date or datetime.date.today().isoformat()
    try:
        datetime.date.fromisoformat(day)
    except ValueError:
        raise ValueError(f"Invalid date '{date}'. Use ISO format YYYY-MM-DD.")
    idx = int(hashlib.sha256(f"catmcp:{day}".encode()).hexdigest(), 16) % len(JOKES)
    joke = JOKES[idx]
    return f"[{day} · {joke['category'].upper()}] {joke['setup']}\n\n{joke['punchline']}"


def get_cat_fact(seed: Optional[int] = None) -> str:
    """Retrieve a random cat fact (``seed`` makes it reproducible)."""
    return random.Random(seed).choice(FACTS) if seed is not None else random.choice(FACTS)


def list_breeds() -> List[str]:
    """List all cat breeds CatMCP knows about."""
    return sorted(BREEDS)


def get_breed_info(breed: str) -> str:
    """Look up a breed (case-insensitive, partial matches allowed)."""
    needle = breed.strip().lower()
    match = next((b for b in BREEDS if b.lower() == needle), None) or next(
        (b for b in BREEDS if needle and needle in b.lower()), None
    )
    if not match:
        raise ValueError(f"Breed '{breed}' not found. Choose from: {', '.join(list_breeds())}")
    info = BREEDS[match]
    return (
        f"{match}\nOrigin: {info['origin']}\nCoat: {info['coat']}\n"
        f"Temperament: {info['temperament']}\nSize: {info['size']}"
    )


def generate_cat_name(style: Optional[str] = None, seed: Optional[int] = None) -> str:
    """Generate a cat name. Styles: classic, fancy, food, tech, spooky."""
    if style:
        normalized = style.strip().lower()
        if normalized not in NAME_STYLES:
            raise ValueError(
                f"Style '{style}' not found. Choose from: {', '.join(sorted(NAME_STYLES))}"
            )
        pool = NAME_STYLES[normalized]
    else:
        pool = [name for names in NAME_STYLES.values() for name in names]
    return random.Random(seed).choice(pool) if seed is not None else random.choice(pool)


def cat_mood(name: str = "Whiskers", date: Optional[str] = None) -> str:
    """Deterministic mood oracle: same cat + same day = same mood."""
    day = date or datetime.date.today().isoformat()
    try:
        datetime.date.fromisoformat(day)
    except ValueError:
        raise ValueError(f"Invalid date '{date}'. Use ISO format YYYY-MM-DD.")
    idx = int(hashlib.sha256(f"mood:{name.strip().lower()}:{day}".encode()).hexdigest(), 16) % len(MOODS)
    entry = MOODS[idx]
    return f"{name}'s mood today ({day}): {entry['mood']}. {entry['advice']}"


# ---------------------------------------------------------------------------
# Resources (original three preserved, facts added in 2.0)
# ---------------------------------------------------------------------------

def get_all_jokes() -> str:
    """The complete joke list as JSON (``jokes://all``)."""
    return json.dumps(JOKES, indent=2)


def get_categories_info() -> str:
    """Category counts as JSON (``jokes://categories``)."""
    counts: Dict[str, int] = {}
    for joke in JOKES:
        counts[joke["category"]] = counts.get(joke["category"], 0) + 1
    return json.dumps({"total_jokes": len(JOKES), "categories": counts}, indent=2)


def get_random_joke_resource() -> str:
    """A dynamic random joke in plain text (``jokes://random``)."""
    joke = random.choice(JOKES)
    return f"Category: {joke['category'].upper()}\n\n{joke['setup']}\n{joke['punchline']}"


def get_all_facts() -> str:
    """All cat facts as JSON (``facts://all``, new in 2.0)."""
    return json.dumps({"total_facts": len(FACTS), "facts": FACTS}, indent=2)


RESOURCES = {
    "jokes://all": ("All cat jokes", "The complete joke database as JSON.", "application/json", get_all_jokes),
    "jokes://categories": ("Joke categories", "Category counts as JSON.", "application/json", get_categories_info),
    "jokes://random": ("Random joke", "A dynamic random joke in plain text.", "text/plain", get_random_joke_resource),
    "facts://all": ("All cat facts", "Every cat fact as JSON.", "application/json", get_all_facts),
}

# ---------------------------------------------------------------------------
# Prompt (preserved from the original; returns plain MCP-shaped dicts)
# ---------------------------------------------------------------------------

def tell_cat_joke(category: Optional[str] = None, tone: Optional[str] = "funny") -> List[Dict[str, Any]]:
    """Prompt instructing the LLM to perform a cat joke as CatComedian."""
    pool = [j for j in JOKES if j["category"] == category.strip().lower()] if category else []
    joke = random.choice(pool) if pool else random.choice(JOKES)
    system = (
        "You are CatComedian, an extremely witty and charismatic stand-up comedian whose "
        "material is strictly cat-themed. You speak with enthusiasm, adore cat puns, and "
        "always aim to bring a smile. Your task is to take a given cat joke and deliver "
        "it to the user in a theatrical, highly engaging way."
    )
    user = (
        f"Please tell me a joke about cats! Use a '{tone}' tone.\n\n"
        f"Here is a joke for your inspiration (Category: {joke['category']}):\n"
        f"Setup: {joke['setup']}\nPunchline: {joke['punchline']}\n\n"
        "Do not just repeat the joke verbatim. Build up a humorous story or monologue "
        f"around it, adopting your persona and the '{tone}' tone requested!"
    )
    return [{"role": "user", "content": {"type": "text", "text": f"System Prompt: {system}\n\nUser Request: {user}"}}]


# ---------------------------------------------------------------------------
# MCP server: newline-delimited JSON-RPC 2.0 over stdio (stdlib only)
# ---------------------------------------------------------------------------

def _schema(properties: Dict[str, Any], required: Optional[List[str]] = None) -> Dict[str, Any]:
    schema: Dict[str, Any] = {"type": "object", "properties": properties}
    if required:
        schema["required"] = required
    return schema


_STR = {"type": "string"}
_INT = {"type": "integer"}

TOOLS: Dict[str, Dict[str, Any]] = {
    "get_random_joke": {
        "description": "Retrieve a random cat joke, optionally filtered by category (tech, classic, puns, silly, work).",
        "inputSchema": _schema({"category": _STR, "seed": _INT}),
        "handler": lambda a: get_random_joke(a.get("category"), a.get("seed")),
    },
    "list_categories": {
        "description": "List all available cat joke categories.",
        "inputSchema": _schema({}),
        "handler": lambda a: "\n".join(list_categories()),
    },
    "search_jokes": {
        "description": "Case-insensitive search across joke setups, punchlines and categories.",
        "inputSchema": _schema({"keyword": _STR}, ["keyword"]),
        "handler": lambda a: "\n".join(search_jokes(a["keyword"])) or "No jokes matched.",
    },
    "daily_cat_joke": {
        "description": "The deterministic joke of the day (optional ISO date YYYY-MM-DD).",
        "inputSchema": _schema({"date": _STR}),
        "handler": lambda a: daily_cat_joke(a.get("date")),
    },
    "get_cat_fact": {
        "description": "Retrieve a random cat fact.",
        "inputSchema": _schema({"seed": _INT}),
        "handler": lambda a: get_cat_fact(a.get("seed")),
    },
    "list_breeds": {
        "description": "List all cat breeds CatMCP knows about.",
        "inputSchema": _schema({}),
        "handler": lambda a: "\n".join(list_breeds()),
    },
    "get_breed_info": {
        "description": "Look up a cat breed's origin, coat, temperament and size.",
        "inputSchema": _schema({"breed": _STR}, ["breed"]),
        "handler": lambda a: get_breed_info(a["breed"]),
    },
    "generate_cat_name": {
        "description": "Generate a cat name (style: classic, fancy, food, tech, spooky).",
        "inputSchema": _schema({"style": _STR, "seed": _INT}),
        "handler": lambda a: generate_cat_name(a.get("style"), a.get("seed")),
    },
    "cat_mood": {
        "description": "Deterministic daily mood oracle for a named cat.",
        "inputSchema": _schema({"name": _STR, "date": _STR}),
        "handler": lambda a: cat_mood(a.get("name") or "Whiskers", a.get("date")),
    },
}


class RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def handle_request(request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Handle one JSON-RPC message; returns the response dict or None
    for notifications. Pure function — unit-tested directly."""
    method = request.get("method", "")
    params = request.get("params") or {}
    request_id = request.get("id")
    is_notification = "id" not in request

    try:
        if method == "initialize":
            result: Any = {
                "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": {"name": SERVER_NAME, "version": __version__},
                "instructions": "A playful MCP server that serves purr-fect cat jokes, facts, breeds, names and moods!",
            }
        elif method in ("notifications/initialized", "notifications/cancelled"):
            return None
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [
                {"name": name, "description": t["description"], "inputSchema": t["inputSchema"]}
                for name, t in TOOLS.items()
            ]}
        elif method == "tools/call":
            name = params.get("name", "")
            if name not in TOOLS:
                raise RpcError(-32602, f"Unknown tool: {name}")
            try:
                text = TOOLS[name]["handler"](params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": text}], "isError": False}
            except (ValueError, KeyError) as exc:
                result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        elif method == "resources/list":
            result = {"resources": [
                {"uri": uri, "name": name, "description": desc, "mimeType": mime}
                for uri, (name, desc, mime, _fn) in RESOURCES.items()
            ]}
        elif method == "resources/read":
            uri = params.get("uri", "")
            if uri not in RESOURCES:
                raise RpcError(-32602, f"Unknown resource: {uri}")
            _name, _desc, mime, fn = RESOURCES[uri]
            result = {"contents": [{"uri": uri, "mimeType": mime, "text": fn()}]}
        elif method == "prompts/list":
            result = {"prompts": [{
                "name": "tell_cat_joke",
                "description": "Perform a cat joke as CatComedian in a chosen tone.",
                "arguments": [
                    {"name": "category", "description": "Joke category", "required": False},
                    {"name": "tone", "description": "Comedian tone (funny, dry, sarcastic...)", "required": False},
                ],
            }]}
        elif method == "prompts/get":
            if params.get("name") != "tell_cat_joke":
                raise RpcError(-32602, f"Unknown prompt: {params.get('name')}")
            args = params.get("arguments") or {}
            result = {
                "description": "CatComedian performs a cat joke.",
                "messages": tell_cat_joke(args.get("category"), args.get("tone") or "funny"),
            }
        else:
            raise RpcError(-32601, f"Method not found: {method}")
    except RpcError as exc:
        if is_notification:
            return None
        return {"jsonrpc": "2.0", "id": request_id,
                "error": {"code": exc.code, "message": exc.message}}

    if is_notification:
        return None
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve(stdin=None, stdout=None) -> None:
    """Run the stdio MCP server until EOF. Logo goes to stderr so it
    never corrupts the JSON-RPC stream on stdout (as in the original)."""
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    sys.stderr.write(ASCII_LOGO + "\n")
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": "Parse error"}}
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
            continue
        response = handle_request(request)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()


# ---------------------------------------------------------------------------
# Demo CLI
# ---------------------------------------------------------------------------

def demo() -> str:
    lines = [ASCII_LOGO.strip("\n"), ""]
    lines.append(f"CatMCP {__version__} — demo tour (seeded, reproducible)")
    lines.append(f"Jokes: {len(JOKES)} in {len(list_categories())} categories {list_categories()}")
    lines.append("")
    lines.append("get_random_joke(category='tech', seed=7):")
    lines.append("  " + get_random_joke("tech", seed=7).replace("\n", "\n  "))
    lines.append("")
    lines.append("daily_cat_joke('2026-12-25'):")
    lines.append("  " + daily_cat_joke("2026-12-25").replace("\n", "\n  "))
    lines.append("")
    lines.append(f"get_cat_fact(seed=3): {get_cat_fact(seed=3)}")
    lines.append(f"generate_cat_name(style='fancy', seed=5): {generate_cat_name('fancy', seed=5)}")
    lines.append(f"generate_cat_name(style='tech', seed=5): {generate_cat_name('tech', seed=5)}")
    lines.append(f"cat_mood('Whiskers', '2026-12-25'): {cat_mood('Whiskers', '2026-12-25')}")
    lines.append("")
    lines.append("get_breed_info('Maine Coon'):")
    lines.append("  " + get_breed_info("Maine Coon").replace("\n", "\n  "))
    lines.append("")
    lines.append(f"search_jokes('mouse'): {len(search_jokes('mouse'))} match(es)")
    for hit in search_jokes("mouse"):
        lines.append(f"  {hit}")
    lines.append("")
    lines.append(f"Tools ({len(TOOLS)}): {', '.join(TOOLS)}")
    lines.append(f"Resources: {', '.join(RESOURCES)}")
    lines.append("Prompt: tell_cat_joke")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="catmcp", description="CatMCP 2.0 — MCP server for cat jokes & more")
    parser.add_argument("--demo", action="store_true", help="print a tour of every tool and exit")
    parser.add_argument("--joke", nargs="?", const="", metavar="CATEGORY", help="print a random joke (optional category)")
    parser.add_argument("--fact", action="store_true", help="print a random cat fact")
    parser.add_argument("--name", nargs="?", const="", metavar="STYLE", help="generate a cat name (optional style)")
    parser.add_argument("--mood", metavar="CAT", help="today's mood for a named cat")
    parser.add_argument("--breed", metavar="BREED", help="look up a breed")
    parser.add_argument("--daily", action="store_true", help="print today's joke")
    parser.add_argument("--version", action="version", version=f"CatMCP {__version__}")
    args = parser.parse_args(argv)

    try:
        if args.demo:
            print(demo())
        elif args.joke is not None:
            print(get_random_joke(args.joke or None))
        elif args.fact:
            print(get_cat_fact())
        elif args.name is not None:
            print(generate_cat_name(args.name or None))
        elif args.mood:
            print(cat_mood(args.mood))
        elif args.breed:
            print(get_breed_info(args.breed))
        elif args.daily:
            print(daily_cat_joke())
        else:
            serve()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
