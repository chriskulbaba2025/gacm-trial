"""Record governed errors and force a lesson when the same one happens again.

Confirmed shared Charter constraints are actionable immediately across applications.
Ordinary product first occurrence: remembered as WATCHING.
Second distinct occurrence: ACTION_REQUIRED. A project-scoped rule is written into the
process document supplied to every governed builder, and ``check`` fails until a root
cause, a prevention rule and an existing regression check are recorded.
Recurrence after that: ACTION_REQUIRED again, because the prevention did not hold.

This repository is public. Raw error text, paths and output are never stored; only
controlled labels and a fingerprint of the normalized text.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Iterable

SCHEMA = "GACM_REPEAT_ERROR_LEDGER_V1"
LEDGER = "memory/repeat_errors.json"
# gacm-controller supplies this document, at the pinned Charter commit, to every native builder.
PROCESS_DOC = "docs/GACM_RED_QUEEN_TOKEN_EFFICIENCY_PROCESS_V1.md"
BEGIN = "<!-- BEGIN GENERATED REPEATED-ERROR RULES -->"
END = "<!-- END GENERATED REPEATED-ERROR RULES -->"
REPEAT_THRESHOLD = 2
SHARED = "charter-global"


def threshold(entry: dict[str, Any]) -> int:
    return 1 if entry["project"] == SHARED else REPEAT_THRESHOLD
MAX_RULES = 40

FAILURE_SCHEMA = "GACM_INDEPENDENT_FAILURE_V1"
STATE_SCHEMA = "GACM_SEQUENTIAL_BATCH_STATE_V1"
# Consequences of failures that already have their own receipts, not separate errors.
_CONSEQUENCES = ("THREE_FAILED_REPAIRS_RESET_DIAGNOSIS_REQUIRED", "TRANCHE_REPAIR_BOUND_EXHAUSTED")

_PROJECT = re.compile(r"[a-z][a-z0-9-]{2,63}")
_LABEL = re.compile(r"[A-Za-z0-9._:-]{1,160}")
_IDENTITY = re.compile(r"[A-Za-z0-9._:-]{1,300}")
_SECRET = re.compile(
    r"\bbearer\s+\S+|\b(?:sk-|gh[opsu]_|github_pat_|xox[abprs]-|AKIA)[A-Za-z0-9_-]{8,}"
    r"|(?:api[_-]?key|token|secret|password)\s*[=:]\s*\S+", re.IGNORECASE)


class LedgerError(ValueError):
    """The ledger, evidence or requested change is not acceptable."""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize(text: str) -> str:
    """Remove values that differ between two runs of the same error."""
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
    text = re.sub(r"[A-Za-z]:\\[^\s\"']+|(?<![\w/])/[^\s\"':]+", "<path>", text)
    text = re.sub(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b|\b[0-9a-f]{12,64}\b", "<id>", text, flags=re.I)
    text = re.sub(r"\d+", "<n>", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def failure_text(reason: str) -> str:
    """Keep the lines that identify a failure: failing test names, else error lines."""
    lines = reason.splitlines()
    titles = [re.sub(r"^\s*not ok\s+\d*\s*-?\s*", "", line) for line in lines if re.match(r"^\s*not ok\b", line)]
    if not titles:
        titles = [line for line in lines if re.search(r"\b\w*(?:Error|Exception)\b|\bE[A-Z]{4,}\b", line)]
    return "\n".join(sorted({normalize(line) for line in titles} - {""}))


def empty_ledger() -> dict[str, Any]:
    return {"schema": SCHEMA, "errors": {}}


def load(root: Path) -> dict[str, Any]:
    path = root / LEDGER
    if not path.is_file():
        raise LedgerError("LEDGER_MISSING")
    ledger = json.loads(path.read_text(encoding="utf-8"))
    validate(ledger)
    return ledger


def validate(ledger: Any) -> None:
    if not isinstance(ledger, dict) or set(ledger) != {"schema", "errors"} or ledger["schema"] != SCHEMA:
        raise LedgerError("LEDGER_SCHEMA_INVALID")
    if not isinstance(ledger["errors"], dict):
        raise LedgerError("LEDGER_SCHEMA_INVALID")
    for error_id, entry in ledger["errors"].items():
        try:
            valid = (set(entry) == {"project", "label", "fingerprint", "occurrences", "lessons"}
                     and _PROJECT.fullmatch(entry["project"]) and _LABEL.fullmatch(entry["label"])
                     and re.fullmatch(r"[0-9a-f]{64}", entry["fingerprint"])
                     and error_id == "RE-" + entry["fingerprint"][:12]
                     and entry["occurrences"] and all(_IDENTITY.fullmatch(o) for o in entry["occurrences"])
                     and len(set(entry["occurrences"])) == len(entry["occurrences"]))
            after = 0
            for lesson in entry["lessons"]:
                valid = (valid and set(lesson) == {"after_occurrences", "root_cause", "prevention", "check"}
                         and type(lesson["after_occurrences"]) is int
                         and max(after, threshold(entry) - 1) < lesson["after_occurrences"] <= len(entry["occurrences"]))
                after = lesson["after_occurrences"]
                for field in ("root_cause", "prevention", "check"):
                    _clean(lesson[field], field)
        except (KeyError, TypeError, AttributeError) as error:
            raise LedgerError(f"LEDGER_ENTRY_INVALID:{error_id}") from error
        if not valid:
            raise LedgerError(f"LEDGER_ENTRY_INVALID:{error_id}")


def status(entry: dict[str, Any]) -> str:
    seen = len(entry["occurrences"])
    if seen < threshold(entry):
        return "WATCHING"
    lessons = entry["lessons"]
    return "GUARDED" if lessons and lessons[-1]["after_occurrences"] == seen else "ACTION_REQUIRED"


def observe(ledger: dict[str, Any], project: str, label: str, text: str, occurrence: str) -> tuple[str, bool]:
    """Add one occurrence. Re-reading the same evidence never counts as a repeat."""
    if not _PROJECT.fullmatch(project):
        raise LedgerError("PROJECT_INVALID")
    if not _LABEL.fullmatch(label) or not _IDENTITY.fullmatch(occurrence):
        raise LedgerError("EVIDENCE_IDENTITY_INVALID")
    fingerprint = _sha(json.dumps([project, label.split(":", 1)[0], text or label]))
    error_id = "RE-" + fingerprint[:12]
    entry = ledger["errors"].setdefault(
        error_id, {"project": project, "label": label, "fingerprint": fingerprint, "occurrences": [], "lessons": []})
    if entry["fingerprint"] != fingerprint:
        raise LedgerError("FINGERPRINT_COLLISION")
    if occurrence in entry["occurrences"]:
        return error_id, False
    entry["occurrences"].append(occurrence)
    return error_id, True


def shared_constraint(ledger: dict[str, Any], family: str, observation: str) -> tuple[str, bool]:
    """The maintainer classifies a verified cause. Never infer it from untrusted text."""
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{2,95}", family):
        raise LedgerError("SHARED_FAMILY_INVALID")
    if not re.fullmatch(r"[a-f0-9]{64}", observation):
        raise LedgerError("SHARED_EVIDENCE_DIGEST_REQUIRED")
    return observe(ledger, SHARED, family, family, observation)


def ingest(ledger: dict[str, Any], project: str, evidence: Path) -> list[str]:
    """Read controller failure receipts and held batch states. Never changes the evidence."""
    if project == SHARED:
        raise LedgerError("EXPLICIT_SHARED_CLASSIFICATION_REQUIRED")
    if evidence.is_symlink() or not evidence.exists():
        raise LedgerError("EVIDENCE_UNAVAILABLE")
    files = [evidence] if evidence.is_file() else sorted(p for p in evidence.rglob("*.json") if not p.is_symlink())
    recognized = 0
    added = []
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as error:
            raise LedgerError(f"EVIDENCE_UNREADABLE:{path.name}") from error
        if not isinstance(data, dict) or data.get("schema") not in (FAILURE_SCHEMA, STATE_SCHEMA):
            continue
        recognized += 1
        try:
            if data["schema"] == FAILURE_SCHEMA:
                label, occurrence, text = data["family"], data["runId"], failure_text(data["reason"])
            else:
                reason = data.get("reason") or ""
                if data["phase"] not in ("HOLD", "FAIL") or not reason or reason.startswith(_CONSEQUENCES):
                    continue
                token = re.match(r"[A-Z][A-Z0-9_]*(?::[A-Z][A-Z0-9_]*(?![\w.]))*", reason)
                label = token.group(0)[:160] if token else "UNCLASSIFIED_HOLD"
                text = normalize(reason)
                occurrence = f"{data['batchId']}:{data['executionCount']}:{_sha(text)[:12]}"
        except (KeyError, TypeError, AttributeError) as error:
            raise LedgerError(f"EVIDENCE_INVALID:{path.name}") from error
        error_id, new = observe(ledger, project, label, text, occurrence)
        if new:
            added.append(error_id)
    if not recognized:
        raise LedgerError("NO_RECOGNIZED_EVIDENCE")
    return added


def _clean(value: Any, field: str) -> str:
    if not isinstance(value, str) or not 10 <= len(value) <= 400 or re.search(r"[\x00-\x1f\x7f]|<!--|-->", value):
        raise LedgerError(f"LESSON_FIELD_INVALID:{field}")
    if _SECRET.search(value):
        raise LedgerError(f"LESSON_CONTAINS_SECRET:{field}")
    return value


def resolve(ledger: dict[str, Any], error_id: str, root_cause: str, prevention: str, check: str) -> None:
    entry = ledger["errors"].get(error_id)
    if entry is None:
        raise LedgerError("UNKNOWN_ERROR_ID")
    if status(entry) != "ACTION_REQUIRED":
        raise LedgerError("NO_ACTION_REQUIRED")
    if any(normalize(lesson["prevention"]) == normalize(prevention) for lesson in entry["lessons"]):
        raise LedgerError("PREVENTION_ALREADY_FAILED")
    entry["lessons"].append({
        "after_occurrences": len(entry["occurrences"]), "root_cause": _clean(root_cause, "root_cause"),
        "prevention": _clean(prevention, "prevention"), "check": _clean(check, "check")})


def render(ledger: dict[str, Any]) -> str:
    repeated = [(k, e) for k, e in sorted(ledger["errors"].items()) if status(e) != "WATCHING"]
    if len(repeated) > MAX_RULES:
        raise LedgerError("TOO_MANY_RULES_CONSOLIDATE_FIRST")
    lines = [
        BEGIN, "## Repeated-error rules (generated)", "",
        f"Generated from `{LEDGER}`; do not edit by hand. Rules marked charter-global apply to every project. Other rules stay local.",
        "These rules add checks. They never expand scope, budget, retries, permissions or approval.", ""]
    if not repeated:
        lines += ["No repeated errors are recorded.", ""]
    for error_id, entry in repeated:
        lines += [f"### {error_id} | {entry['project']} | {entry['label']}", "",
                  f"Seen {len(entry['occurrences'])} times. Status: {status(entry)}.", ""]
        if status(entry) == "ACTION_REQUIRED":
            lines += ["- Do not retry the earlier fix. Diagnose the root cause before editing.",
                      "- Reproduce the error with a check that fails first, then make that check pass.",
                      "- Report the root cause, the prevention and the check so this rule can be completed."]
            if entry["lessons"]:
                lines.append(f"- This prevention did not hold: {entry['lessons'][-1]['prevention']}")
        else:
            lesson = entry["lessons"][-1]
            lines += [f"- Root cause: {lesson['root_cause']}", f"- Always: {lesson['prevention']}",
                      f"- Required check: {lesson['check']}"]
        lines.append("")
    return "\n".join(lines + [END])


def _with_rules(document: str, block: str) -> str:
    if document.count(BEGIN) != 1 or document.count(END) != 1 or document.index(BEGIN) > document.index(END):
        raise LedgerError("PROCESS_DOCUMENT_MARKERS_INVALID")
    return document[:document.index(BEGIN)] + block + document[document.index(END) + len(END):]


def save(root: Path, ledger: dict[str, Any]) -> None:
    """Write memory and process together so neither can be updated alone."""
    validate(ledger)
    document = root / PROCESS_DOC
    updated = _with_rules(document.read_text(encoding="utf-8"), render(ledger))
    for path, content in ((root / LEDGER, json.dumps(ledger, indent=2, sort_keys=True) + "\n"), (document, updated)):
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)


def _history_reasons(before: dict[str, Any], after: dict[str, Any]) -> Iterable[str]:
    for error_id, old in before["errors"].items():
        new = after["errors"].get(error_id)
        if new is None or any(old[k] != new[k] for k in ("project", "label", "fingerprint")) or any(new[key][:len(old[key])] != old[key] for key in ("occurrences", "lessons")):
            yield f"HISTORY_REWRITTEN:{error_id}"


def check(root: Path, base: str | None = None) -> dict[str, Any]:
    reasons: list[str] = []
    try:
        ledger = load(root)
        document = (root / PROCESS_DOC).read_text(encoding="utf-8")
        if _with_rules(document, render(ledger)) != document:
            reasons.append("PROCESS_NOT_SYNCHRONIZED_WITH_MEMORY")
        reasons += [f"ACTION_REQUIRED:{k}" for k, e in sorted(ledger["errors"].items()) if status(e) == "ACTION_REQUIRED"]
        if base:
            git = ["git", "-C", str(root)]
            subprocess.run([*git, "rev-parse", "--verify", f"{base}^{{commit}}"], check=True, capture_output=True)
            if subprocess.run([*git, "ls-tree", "--name-only", base, "--", LEDGER],
                              check=True, capture_output=True, text=True).stdout.strip():
                shown = subprocess.run([*git, "show", f"{base}:{LEDGER}"], check=True, capture_output=True, encoding="utf-8")
                reasons += _history_reasons(json.loads(shown.stdout), ledger)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        reasons.append(str(error) if isinstance(error, LedgerError) else f"UNVERIFIABLE:{type(error).__name__}")
    return {"status": "FAIL" if reasons else "PASS", "reasons": reasons}
