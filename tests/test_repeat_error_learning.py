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
        code, output = self.cli("shared", "--family", "SIGNED_CHECK_ARGUMENT_BOUNDARY_LOSS", "--evidence-sha256", "a" * 64)
        self.assertEqual(code, 2)
        return output["action_required"][0]

    def test_project_receipts_never_mutate_charter_memory_or_process(self) -> None:
        before, memory = self.document(), (self.root / learning.LEDGER).read_bytes()
        self.receipt("batch-T1-1")
        self.receipt("third-T1-1")
        for app in ("fixture-text", "fixture-json"):
            code, output = self.ingest(app)
            self.assertEqual(code, 0)
            self.assertEqual(output["status"], "LOCAL_EVIDENCE_ONLY")
            self.assertEqual(output["recorded"], [])
            self.assertEqual(len(output["observed"]), 2)
        self.assertEqual((self.root / learning.LEDGER).read_bytes(), memory)
        self.assertEqual(self.document(), before)
        self.assertEqual(self.cli("check")[0], 0)

    def test_shared_confirmed_defect_is_actionable_before_replacement(self) -> None:
        error_id = self.repeat()
        self.assertNotIn(error_id, self.document())
        self.assertEqual(self.cli("check"), (1, {"status": "FAIL", "reasons": [f"ACTION_REQUIRED:{error_id}"]}))
        self.assertEqual(self.resolve(error_id)[0], 0)
        self.assertIn(f"- Current replacement: {PREVENTION}", self.document())
        self.assertEqual(self.cli("check")[0], 0)

    def test_recurrence_retires_old_approach_and_replaces_in_same_family(self) -> None:
        error_id = self.repeat()
        self.resolve(error_id)
        self.assertEqual(self.cli("shared", "--family", "SIGNED_CHECK_ARGUMENT_BOUNDARY_LOSS", "--evidence-sha256", "a" * 64)[0], 0)
        self.assertEqual(self.cli("shared", "--family", "SIGNED_CHECK_ARGUMENT_BOUNDARY_LOSS", "--evidence-sha256", "b" * 64)[0], 2)
        self.assertNotIn(PREVENTION, self.document())
        self.assertEqual(self.resolve(error_id)[1]["reasons"], ["PREVENTION_ALREADY_FAILED"])
        replacement = "Preserve exact arguments throughout the request."
        self.assertEqual(self.resolve(error_id, replacement)[0], 0)
        self.assertIn(replacement, self.document())
        self.assertNotIn(PREVENTION, self.document())
        self.assertEqual(len(learning.load(self.root)["errors"][error_id]["lessons"]), 2)
        self.assertEqual(self.cli("check")[0], 0)

    def test_external_and_product_failures_leave_shared_memory_unchanged(self) -> None:
        before = (self.root / learning.LEDGER).read_bytes()
        for index, reason in enumerate(("EXECUTOR_BLOCKED:AUTHENTICATION_FAILURE:EXECUTOR_CLI_AUTHENTICATION",) * 2
                                       + ("TRANCHE_REPAIR_BOUND_EXHAUSTED",) * 2):
            (self.proof / f"{index}.json").write_text(json.dumps({
                "schema": learning.STATE_SCHEMA, "batchId": f"batch-{index}", "phase": "HOLD",
                "executionCount": 1, "reason": reason}), encoding="utf-8")
        self.assertEqual(self.ingest()[0], 0)
        self.assertEqual((self.root / learning.LEDGER).read_bytes(), before)

    def test_raw_error_text_is_never_stored(self) -> None:
        self.receipt("batch-T1-1")
        self.ingest()
        stored = (self.root / learning.LEDGER).read_text(encoding="utf-8") + self.document()
        self.assertNotIn("secret-client-output", stored)
        self.assertNotIn("second client can approve", stored)

    def test_first_occurrence_is_remembered_without_changing_the_process(self) -> None:
        before = self.document()
        self.receipt("batch-T1-1")
        code, output = self.ingest()
        self.assertEqual(code, 0)
        self.assertEqual(len(output["observed"]), 1)
        self.assertEqual(learning.load(self.root)["errors"], {})
        self.assertEqual(self.document(), before)

    def test_same_receipt_read_twice_is_not_a_repeat(self) -> None:
        self.receipt("batch-T1-1")
        first = self.ingest()
        self.assertEqual(self.ingest(), first)
        self.assertEqual(first[1]["recorded"], [])
        self.assertEqual(learning.load(self.root)["errors"], {})

    def test_second_occurrence_changes_memory_and_process_and_blocks(self) -> None:
        # The old behavior was the defect: only a verified shared approach issue
        # can block qualification of a new Charter release.
        key = self.repeat()
        self.assertEqual(self.resolve(key)[0], 0)
        self.assertEqual(self.cli("shared", "--family", "SIGNED_CHECK_ARGUMENT_BOUNDARY_LOSS", "--evidence-sha256", "c"*64)[0], 2)
        self.assertNotIn(PREVENTION, self.document())
        self.assertEqual(self.cli("check")[1]["reasons"], [f"ACTION_REQUIRED:{key}"])
        self.receipt("batch-local-1")
        self.assertEqual(self.ingest()[0], 0)

    def test_resolution_becomes_a_rule_and_unblocks(self) -> None:
        key = self.repeat()
        self.assertEqual(self.resolve(key)[0], 0)
        self.assertEqual(self.document().count(PREVENTION), 1)
        self.assertEqual(self.cli("check")[0], 0)

    def test_recurrence_after_resolution_blocks_and_rejects_the_same_prevention(self) -> None:
        self.test_recurrence_retires_old_approach_and_replaces_in_same_family()

    def test_different_errors_and_projects_do_not_match(self) -> None:
        self.receipt("batch-T1-1")
        self.receipt("batch-T1-2", title="report exports as PDF")
        one, two = self.ingest("fixture-text"), self.ingest("fixture-json")
        self.assertEqual(one[0], 0)
        self.assertEqual(two[0], 0)
        self.assertEqual(len(set(one[1]["observed"])), 2)
        self.assertTrue(set(one[1]["observed"]).isdisjoint(two[1]["observed"]))
        self.assertEqual(learning.load(self.root)["errors"], {})

    def test_held_batches_repeat_but_consequences_are_ignored(self) -> None:
        self.test_external_and_product_failures_leave_shared_memory_unchanged()
        ledger = learning.empty_ledger()
        ids = learning.ingest(ledger, "fixture-text", self.proof)
        self.assertEqual(len(ids), 2)
        self.assertEqual(len(ledger["errors"]), 1)
        self.assertEqual(learning.load(self.root)["errors"], {})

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
        self.resolve(self.repeat())
        path = self.root / learning.PROCESS_DOC
        path.write_text(self.document().replace(PREVENTION, "Retry freely."), encoding="utf-8")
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
