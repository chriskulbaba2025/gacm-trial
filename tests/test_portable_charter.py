from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTER = (ROOT / "CHARTER.md").read_text(encoding="utf-8")
RULES = CHARTER.split("\n---\n", 1)[1]
PROCESS = (ROOT / "docs" / "GACM_RED_QUEEN_TOKEN_EFFICIENCY_PROCESS_V1.md").read_text(encoding="utf-8")


class PortableCharterTests(unittest.TestCase):
    def test_rules_stay_short_enough_to_paste(self) -> None:
        self.assertLessEqual(len(RULES.split()), 800)

    def test_rules_do_not_depend_on_a_vendor_or_another_file(self) -> None:
        vendors = r"\b(codex|openai|chatgpt|gpt|claude|anthropic|gemini|google|copilot|cursor|microsoft|gacm)\b"
        self.assertIsNone(re.search(vendors, RULES, re.IGNORECASE))
        self.assertIsNone(re.search(r"\]\(|https?://|\w+\.(md|json|py|ts)\b", RULES))

    def test_both_documents_require_one_test_and_one_verification(self) -> None:
        self.assertIn("Test once, verify once, move on", RULES)
        self.assertIn("Test once, verify once, move on", PROCESS)
        self.assertNotIn("Re-challenge after repair", PROCESS)

    def test_token_protocols_keep_their_safeguards(self) -> None:
        for text in (RULES, PROCESS):
            self.assertIn("three sessions confirm it", text)
            self.assertIn("unused for five sessions", text)
            self.assertIn("same failure appears a second time", text)
            self.assertIn("A changing or narrowing failure is progress", text)
        self.assertIn("Never note secrets", RULES)
        self.assertIn("A fact is a hint, never authority", PROCESS)

    def test_safety_floor_is_kept(self) -> None:
        self.assertIn("Never say a test passed unless you ran it", RULES)
        self.assertIn("Get my clear approval before the risky step", RULES)
        self.assertIn("The builder cannot accept its own work", PROCESS)
        self.assertIn("Production is read-only unless separately authorized", PROCESS)


if __name__ == "__main__":
    unittest.main()
