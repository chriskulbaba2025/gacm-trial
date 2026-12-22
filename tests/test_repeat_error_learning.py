from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gacm.learning import repeat_errors as learning

ROOT = Path(__file__).resolve().parents[1]
CAUSE = "The approval lookup only accepts one configured account."
PREVENTION = "Test approval with two different client accounts."
CHECK = "tests/approval.test.ts second client can approve"


class RepeatErrorLearningTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "charter"
        self.proof = Path(temporary.name) / "proof"
        self.proof.mkdir()
        (self.root / "memory").mkdir(parents=True)
        (self.root / "docs").mkdir()
        shutil.copy(ROOT / learning.PROCESS_DOC, self.root / learning.PROCESS_DOC)
        learning.save(self.root, learning.empty_ledger())

    def cli(self, *args: str) -> tuple[int, dict]:
        result = subprocess.run([sys.executable, "-m", "gacm", "learn", *args], cwd=self.root, text=True,
                                capture_output=True, env={**os.environ, "PYTHONPATH": str(ROOT / "src")})
        self.assertTrue(result.stdout, result.stderr)
        return result.returncode, json.loads(result.stdout)

    def receipt(self, run: str, title: str = "second client can approve", family: str = "PRODUCT_DEFECT:approval") -> None:
        reason = (f"approval:Independent verifier receipt: C:\\proof\\{run}.json\nFailed TAP records:\n"
                  f"not ok {len(run)} - {title}\n  duration_ms: 12.{len(run)}\n  secret-client-output")
        (self.proof / f"{run}-independent-failure.json").write_text(json.dumps(
            {"schema": learning.FAILURE_SCHEMA, "runId": run, "family": family, "reason": reason}), encoding="utf-8")

    def ingest(self, project: str = "gensen-voice") -> tuple[int, dict]:
        return self.cli("ingest", "--project", project, "--evidence", str(self.proof))

    def resolve(self, error_id: str, prevention: str = PREVENTION) -> tuple[int, dict]:
        return self.cli("resolve", "--id", error_id, "--root-cause", CAUSE, "--prevention", prevention, "--check", CHECK)

    def document(self) -> str:
        return (self.root / learning.PROCESS_DOC).read_text(encoding="utf-8")

    def repeat(self) -> str:
        self.receipt("batch-T1-1")
        self.receipt("later-batch-T4-2", family="PRODUCT_DEFECT:other-check-id")
        code, output = self.ingest()
        self.assertEqual(code, 2)
        return output["action_required"][0]

    def test_first_occurrence_is_remembered_without_changing_the_process(self) -> None:
        before = self.document()
        self.receipt("batch-T1-1")
        self.assertEqual(self.ingest()[0], 0)
        self.assertEqual(len(learning.load(self.root)["errors"]), 1)
        self.assertEqual(self.document(), before)
        self.assertEqual(self.cli("check")[0], 0)

    def test_same_receipt_read_twice_is_not_a_repeat(self) -> None:
        self.receipt("batch-T1-1")
        self.ingest()
        code, output = self.ingest()
        self.assertEqual((code, output["recorded"]), (0, []))

    def test_second_occurrence_changes_memory_and_process_and_blocks(self) -> None:
        error_id = self.repeat()
        self.assertIn(error_id, self.document())
        self.assertIn("Diagnose the root cause before editing", self.document())
        self.assertEqual(self.cli("check"), (1, {"status": "FAIL", "reasons": [f"ACTION_REQUIRED:{error_id}"]}))

    def test_resolution_becomes_a_rule_and_unblocks(self) -> None:
        self.assertEqual(self.resolve(self.repeat())[0], 0)
        self.assertIn(f"- Always: {PREVENTION}", self.document())
        self.assertEqual(self.cli("check")[0], 0)

    def test_recurrence_after_resolution_blocks_and_rejects_the_same_prevention(self) -> None:
        error_id = self.repeat()
        self.resolve(error_id)
        self.receipt("third-T1-1")
        self.assertEqual(self.ingest()[0], 2)
        self.assertIn(f"This prevention did not hold: {PREVENTION}", self.document())
        self.assertEqual(self.resolve(error_id)[1]["reasons"], ["PREVENTION_ALREADY_FAILED"])
        self.assertEqual(self.resolve(error_id, "Remove the single-account setting entirely.")[0], 0)

    def test_different_errors_and_projects_do_not_match(self) -> None:
        self.receipt("batch-T1-1")
        self.ingest()
        self.ingest("production-prysm")
        self.receipt("batch-T1-2", title="report exports as PDF")
        self.assertEqual(self.ingest()[0], 0)
        self.assertEqual(len(learning.load(self.root)["errors"]), 3)

    def test_held_batches_repeat_but_consequences_are_ignored(self) -> None:
        for index, reason in enumerate(("EXECUTOR_BLOCKED:AUTHENTICATION_FAILURE:EXECUTOR_CLI_AUTHENTICATION",) * 2
                                       + ("TRANCHE_REPAIR_BOUND_EXHAUSTED",) * 2):
            (self.proof / f"{index}.json").write_text(json.dumps({
                "schema": learning.STATE_SCHEMA, "batchId": f"batch-{index}", "phase": "HOLD",
                "executionCount": 1, "reason": reason}), encoding="utf-8")
        self.assertEqual(len(self.ingest()[1]["action_required"]), 1)
        entries = learning.load(self.root)["errors"].values()
        self.assertEqual([e["label"] for e in entries], ["EXECUTOR_BLOCKED:AUTHENTICATION_FAILURE:EXECUTOR_CLI_AUTHENTICATION"])

    def test_raw_error_text_is_never_stored(self) -> None:
        self.repeat()
        stored = (self.root / learning.LEDGER).read_text(encoding="utf-8") + self.document()
        self.assertNotIn("secret-client-output", stored)
        self.assertNotIn("second client can approve", stored)

    def test_unsafe_lesson_text_is_rejected(self) -> None:
        error_id = self.repeat()
        for text in ("Use password=hunter2 for the test login.", "Close early " + learning.END, "First line\nsecond line"):
            self.assertEqual(self.resolve(error_id, text)[0], 1, text)

    def test_malformed_or_missing_evidence_holds_without_changes(self) -> None:
        before = (self.root / learning.LEDGER).read_bytes()
        self.assertEqual(self.ingest()[1]["reasons"], ["NO_RECOGNIZED_EVIDENCE"])
        (self.proof / "broken.json").write_text("{", encoding="utf-8")
        self.assertEqual(self.ingest()[1]["reasons"], ["EVIDENCE_UNREADABLE:broken.json"])
        self.assertEqual((self.root / learning.LEDGER).read_bytes(), before)

    def test_hand_edited_process_is_rejected(self) -> None:
        self.repeat()
        path = self.root / learning.PROCESS_DOC
        path.write_text(self.document().replace("Do not retry the earlier fix.", "Retry freely."), encoding="utf-8")
        self.assertIn("PROCESS_NOT_SYNCHRONIZED_WITH_MEMORY", self.cli("check")[1]["reasons"])

    def test_deleting_a_repeated_error_does_not_pass(self) -> None:
        error_id = self.repeat()
        git = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
               "-c", "commit.gpgsign=false"]
        for command in (["init", "-q"], ["add", "."], ["commit", "-qm", "base"]):
            subprocess.run([*git, *command], check=True, capture_output=True)
        learning.save(self.root, learning.empty_ledger())
        self.assertEqual(self.cli("check")[0], 0)
        self.assertEqual(self.cli("check", "--base", "HEAD")[1]["reasons"], [f"HISTORY_REWRITTEN:{error_id}"])

    def test_unknown_base_fails_closed(self) -> None:
        self.assertEqual(self.cli("check", "--base", "0" * 40)[0], 1)

    def test_repository_memory_and_process_are_synchronized(self) -> None:
        self.assertNotIn("PROCESS_NOT_SYNCHRONIZED_WITH_MEMORY", learning.check(ROOT)["reasons"])


if __name__ == "__main__":
    unittest.main()
