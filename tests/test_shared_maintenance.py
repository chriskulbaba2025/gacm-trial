import copy
import hashlib
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gacm.learning import repeat_errors as learn
from gacm.governance.snapshot import prepare, SOURCES, REPOSITORY
from gacm.promotion.production import review, FIELDS, HEX40, HEX64
from test_provider_authority_promotion_and_schema import promotion_evidence


class SharedMaintenance(unittest.TestCase):
    def test_first_shared_occurrence_and_recurrence(self):
        ledger = learn.empty_ledger()
        case = "PROTECTED_AUTHORITY_DRIFT"
        item, added = learn.shared_constraint(ledger, case, "a"*64)
        self.assertTrue(added)
        self.assertEqual((item, False), learn.shared_constraint(ledger, case, "a"*64))
        entry = ledger["errors"][item]
        self.assertEqual(learn.status(entry), "ACTION_REQUIRED")
        learn.resolve(ledger, item, "Stale installed authority", "Refresh once under lock", "test_snapshot")
        learn.validate(ledger)
        self.assertIn("charter-global", learn.render(ledger))
        self.assertEqual(learn.status(entry), "GUARDED")
        self.assertEqual((item, True), learn.shared_constraint(ledger, case, "b"*64))
        self.assertEqual(learn.status(entry), "ACTION_REQUIRED")
        with self.assertRaises(learn.LedgerError):
            learn.resolve(ledger, item, "Stale authority again", "Refresh once under lock", "test_snapshot")

    def test_product_observations_cannot_self_promote(self):
        ledger = learn.empty_ledger()
        with self.assertRaises(learn.LedgerError):
            learn.ingest(ledger, learn.SHARED, Path("missing"))
        for app in ("application-alpha", "application-beta"):
            key, _ = learn.observe(ledger, app, "TIMEOUT", "timeout", "run")
            self.assertEqual(learn.status(ledger["errors"][key]), "WATCHING")
        self.assertEqual(len(ledger["errors"]), 2)

    def test_snapshot(self):
        with TemporaryDirectory() as d:
            repo = Path(d)
            def git(*args):
                return subprocess.check_output(["git", "-C", d, "-c", "user.name=Fixture",
                    "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "core.autocrlf=false", *args]).decode().strip()
            git("init", "-q")
            for name in SOURCES:
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"prior\n")
            git("add", ".")
            git("commit", "-qm", "baseline")
            old = git("rev-parse", "HEAD")
            text = f"Repository: {REPOSITORY}\nCommit: {old}\n"
            sections = []
            for name in SOURCES:
                blob = git("rev-parse", old+":"+name)
                sections.append(f"## {name}\nGit blob: {blob}\nSource: https://github.com/{REPOSITORY}/blob/{old}/{name}\n\nprior\n")
            text += "\n---\n\n".join(sections)
            pointer = {"governanceCommit":old, "governanceDigest":hashlib.sha256(text.encode()).hexdigest()}
            (repo/"CHARTER.md").write_bytes(b"new rule\n")
            git("commit", "-qam", "amend")
            new = git("rev-parse", "HEAD")
            data, result = prepare(repo, text.encode(), pointer, new)
            self.assertIn(b"new rule", data)
            self.assertEqual(result["changed_sections"], ["CHARTER.md"])
            self.assertFalse(result["activation_authorized"])
            with self.assertRaises(ValueError):
                prepare(repo, text.encode(), pointer, old)
            with self.assertRaises(ValueError):
                prepare(repo, text.encode()+b"extra", pointer, new)
            altered = text.replace("prior", "edited", 1).encode()
            with self.assertRaises(ValueError):
                prepare(repo, altered, dict(pointer, governanceDigest=hashlib.sha256(altered).hexdigest()), new)


def production(project):
    scope = {k: "a"*(40 if k in HEX40 else 64) if k in HEX40 | HEX64 else project+"-"+k for k in FIELDS}
    scope.update(project=project, repository="https://github.com/example/"+project,
                 action="deploy", environment="production", provider_id="provider-a",
                 candidate_sha="b"*40, rollback_target_sha="c"*40,
                 endpoint_identity="https://"+project+".example.invalid")
    e = promotion_evidence(**{k: scope[k] for k in ("candidate_sha", "candidate_artifact_identity",
        "current_authoritative_sha", "rollback_target_sha", "run_id", "operational_context_id")})
    e.pop("external_provider_gate")
    for key in ("external_provider_authority", "external_provider_request"):
        e[key].update({k: scope[k] for k in ("provider_id","account_identity","endpoint_identity","environment")})
    e["external_provider_authority"]["authorization_scope"] = scope["action"]
    e["verification"].update(scope, verification_id=scope["acceptance_digest"])
    e.update(release_scope=scope, verification_receipt_ids=[scope["acceptance_digest"]],
             known_good_targets={scope["rollback_target_sha"]: dict(scope, sha=scope["rollback_target_sha"])},
             settle_required=True, release_unused=True, effects_reconciled=True,
             execution_scope="SIGNED_LOCAL_BATCH_ONLY")
    return e, copy.deepcopy(scope)


class ReleaseReview(unittest.TestCase):
    def test_two_applications_and_cross_project_denial(self):
        a, sa = production("project-alpha")
        b, sb = production("project-beta")
        for e, observed in ((a,sa),(b,sb)):
            r = review(e, observed)
            self.assertEqual(r["status"], "READY_FOR_OWNER", r)
            self.assertFalse(r["execution_authorized"])
        self.assertNotEqual(review(a, sa)["decision_digest"], review(b, sb)["decision_digest"])
        self.assertEqual(review(a, sb)["status"], "HOLD")

    def test_drift_for_every_identity(self):
        e, observed = production("project-alpha")
        for key in FIELDS:
            with self.subTest(key=key):
                self.assertEqual(review(e, dict(observed, **{key:"other"}))["status"], "HOLD")

    def test_denials(self):
        e, observed = production("project-alpha")
        for changes in (dict(verification={}), dict(known_good_targets={}), dict(effects_reconciled=False),
                        dict(verification_receipt_ids=[]), dict(release_unused=False), dict(production_grant=True),
                        dict(external_provider_authority={}), dict(unresolved_blocked=True),
                        dict(verification=dict(e["verification"],issuer_role="BUILDER")),
                        dict(verification=dict(e["verification"],candidate_sha="d"*40)),
                        dict(verification=dict(e["verification"],status="FAIL"))):
            with self.subTest(keys=list(changes)):
                self.assertEqual(review(dict(e, **changes), observed)["status"], "HOLD")
