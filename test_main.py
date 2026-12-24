"""CatMCP 2.0 tests — stdlib unittest (also runnable under pytest).

The original Jules test-suite's 11 checks are preserved in spirit below
(same behaviours, adapted to plain-dict prompts), plus coverage for the
2.0 tools and a full MCP stdio handshake against a real subprocess.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from main import (
    BREEDS,
    FACTS,
    JOKES,
    TOOLS,
    cat_mood,
    daily_cat_joke,
    generate_cat_name,
    get_all_facts,
    get_all_jokes,
    get_breed_info,
    get_categories_info,
    get_cat_fact,
    get_random_joke,
    get_random_joke_resource,
    handle_request,
    list_breeds,
    list_categories,
    search_jokes,
    tell_cat_joke,
)

HERE = Path(__file__).resolve().parent


class OriginalBehaviourTests(unittest.TestCase):
    """The behaviours the Jules original shipped and tested."""

    def test_list_categories(self):
        categories = list_categories()
        self.assertEqual(categories, ["classic", "puns", "silly", "tech", "work"])

    def test_joke_database_preserved(self):
        self.assertEqual(len(JOKES), 24)
        self.assertEqual([j["id"] for j in JOKES], list(range(1, 25)))
        self.assertEqual(JOKES[0]["setup"], "Why did the cat sit on the computer?")

    def test_get_random_joke_no_category(self):
        setup, punchline = get_random_joke().split("\n\n")
        self.assertEqual(
            len([j for j in JOKES if j["setup"] == setup and j["punchline"] == punchline]), 1
        )

    def test_get_random_joke_valid_category(self):
        setup, punchline = get_random_joke("tech").split("\n\n")
        match = [j for j in JOKES if j["setup"] == setup and j["punchline"] == punchline]
        self.assertEqual(match[0]["category"], "tech")

    def test_get_random_joke_invalid_category(self):
        with self.assertRaisesRegex(ValueError, "Category 'nonexistent_category_xyz' not found"):
            get_random_joke("nonexistent_category_xyz")

    def test_search_jokes_matches_and_case_insensitive(self):
        self.assertTrue(any("computer" in r.lower() for r in search_jokes("computer")))
        self.assertEqual(search_jokes("COMPUTER"), search_jokes("computer"))
        self.assertEqual(search_jokes("dog_barking_sound"), [])
        self.assertEqual(search_jokes("   "), [])

    def test_resources(self):
        data = json.loads(get_all_jokes())
        self.assertEqual(len(data), len(JOKES))
        summary = json.loads(get_categories_info())
        self.assertEqual(summary["total_jokes"], len(JOKES))
        self.assertGreaterEqual(summary["categories"]["tech"], 1)
        self.assertIn("Category:", get_random_joke_resource())

    def test_tell_cat_joke_prompt(self):
        messages = tell_cat_joke(category="tech", tone="sarcastic")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["role"], "user")
        text = messages[0]["content"]["text"]
        self.assertIn("sarcastic", text)
        self.assertIn("CatComedian", text)


class NewIn20Tests(unittest.TestCase):
    def test_seeded_joke_is_reproducible(self):
        self.assertEqual(get_random_joke("tech", seed=7), get_random_joke("tech", seed=7))

    def test_daily_joke_deterministic_and_validates_date(self):
        self.assertEqual(daily_cat_joke("2026-12-25"), daily_cat_joke("2026-12-25"))
        self.assertIn("2026-12-25", daily_cat_joke("2026-12-25"))
        with self.assertRaises(ValueError):
            daily_cat_joke("25/12/2026")

    def test_cat_fact(self):
        self.assertIn(get_cat_fact(seed=3), FACTS)
        self.assertEqual(get_cat_fact(seed=3), get_cat_fact(seed=3))
        facts = json.loads(get_all_facts())
        self.assertEqual(facts["total_facts"], len(FACTS))

    def test_breeds(self):
        self.assertEqual(list_breeds(), sorted(BREEDS))
        self.assertIn("Thailand", get_breed_info("siamese"))       # case-insensitive
        self.assertIn("Maine Coon", get_breed_info("maine"))       # partial match
        with self.assertRaises(ValueError):
            get_breed_info("Direwolf")

    def test_name_generator(self):
        self.assertEqual(generate_cat_name("fancy", seed=5), generate_cat_name("fancy", seed=5))
        self.assertTrue(generate_cat_name())
        with self.assertRaises(ValueError):
            generate_cat_name("royal")

    def test_cat_mood_deterministic(self):
        self.assertEqual(cat_mood("Whiskers", "2026-12-25"), cat_mood("Whiskers", "2026-12-25"))
        self.assertIn("Whiskers", cat_mood("Whiskers", "2026-12-25"))
        with self.assertRaises(ValueError):
            cat_mood("Whiskers", "tomorrow")


class ProtocolTests(unittest.TestCase):
    def rpc(self, method, params=None, request_id=1):
        return handle_request(
            {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}}
        )

    def test_initialize(self):
        result = self.rpc("initialize", {"protocolVersion": "2024-11-05"})["result"]
        self.assertEqual(result["serverInfo"], {"name": "CatMCP", "version": "2.0.0"})
        self.assertEqual(result["protocolVersion"], "2024-11-05")
        self.assertEqual(set(result["capabilities"]), {"tools", "resources", "prompts"})

    def test_notification_gets_no_reply(self):
        self.assertIsNone(handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_tools_list_and_call(self):
        tools = self.rpc("tools/list")["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, set(TOOLS))
        self.assertEqual(len(tools), 9)
        for tool in tools:
            self.assertEqual(tool["inputSchema"]["type"], "object")
        call = self.rpc("tools/call", {"name": "get_random_joke",
                                       "arguments": {"category": "tech", "seed": 7}})["result"]
        self.assertFalse(call["isError"])
        self.assertIn("Claw-d services!", call["content"][0]["text"])

    def test_tool_error_is_iserror_not_crash(self):
        call = self.rpc("tools/call", {"name": "get_random_joke",
                                       "arguments": {"category": "nope"}})["result"]
        self.assertTrue(call["isError"])
        self.assertIn("not found", call["content"][0]["text"])

    def test_unknown_tool_and_method(self):
        self.assertEqual(self.rpc("tools/call", {"name": "bark"})["error"]["code"], -32602)
        self.assertEqual(self.rpc("nope/nope")["error"]["code"], -32601)

    def test_resources_and_prompts_over_rpc(self):
        uris = {r["uri"] for r in self.rpc("resources/list")["result"]["resources"]}
        self.assertEqual(uris, {"jokes://all", "jokes://categories", "jokes://random", "facts://all"})
        read = self.rpc("resources/read", {"uri": "jokes://categories"})["result"]
        self.assertEqual(json.loads(read["contents"][0]["text"])["total_jokes"], 24)
        prompt = self.rpc("prompts/get", {"name": "tell_cat_joke",
                                          "arguments": {"tone": "dry"}})["result"]
        self.assertIn("dry", prompt["messages"][0]["content"]["text"])
        self.assertEqual(self.rpc("ping")["result"], {})


class StdioHandshakeTests(unittest.TestCase):
    """End-to-end: spawn the real server and speak MCP over stdio."""

    def test_full_handshake(self):
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "unittest", "version": "1.0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "cat_mood", "arguments": {"name": "Whiskers", "date": "2026-12-25"}}},
            {"jsonrpc": "2.0", "id": 4, "method": "resources/read",
             "params": {"uri": "jokes://categories"}},
        ]
        proc = subprocess.run(
            [sys.executable, str(HERE / "main.py")],
            input="\n".join(json.dumps(r) for r in requests) + "\n",
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CatMCP 2.0", proc.stderr)  # logo on stderr, not stdout
        replies = [json.loads(line) for line in proc.stdout.strip().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4])  # notification unanswered
        self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "CatMCP")
        self.assertEqual(len(replies[1]["result"]["tools"]), 9)
        self.assertIn("Loaf mode", replies[2]["result"]["content"][0]["text"])
        self.assertEqual(json.loads(replies[3]["result"]["contents"][0]["text"])["total_jokes"], 24)


if __name__ == "__main__":
    unittest.main()
