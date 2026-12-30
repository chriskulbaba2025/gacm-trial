from __future__ import annotations

import argparse
import json
from pathlib import Path

from .gate.core import postcheck, preflight, reviewed_candidate, tranche_id_for_range
from .learning import repeat_errors
from .metrics.guard import compare
from .metrics.report import load_fixture, render_report
from .metrics.run_record import build_record, write_record


def learn_main(root: Path, args: argparse.Namespace) -> int:
    if args.learn_command == "check":
        verdict = repeat_errors.check(root, args.base)
        print(json.dumps(verdict, sort_keys=True))
        return 0 if verdict["status"] == "PASS" else 1
    try:
        ledger = repeat_errors.load(root)
        if args.learn_command == "shared":
            error_id, added = repeat_errors.shared_constraint(ledger, args.family, args.evidence_sha256)
            recorded = [error_id] if added else []
        elif args.learn_command == "ingest":
            observed = repeat_errors.ingest(repeat_errors.empty_ledger(), args.project, Path(args.evidence))
            print(json.dumps({"status": "LOCAL_EVIDENCE_ONLY", "recorded": [], "observed": observed}, sort_keys=True))
            return 0
        else:
            repeat_errors.resolve(ledger, args.id, args.root_cause, args.prevention, args.check)
            recorded = [args.id]
        if recorded:
            repeat_errors.save(root, ledger)
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "HOLD", "reasons": [str(error)]}, sort_keys=True))
        return 1
    required = [k for k, e in sorted(ledger["errors"].items()) if e["project"] == repeat_errors.SHARED and repeat_errors.status(e) == "ACTION_REQUIRED"]
    print(json.dumps({"status": "ACTION_REQUIRED" if required else "PASS", "recorded": recorded, "action_required": required}, sort_keys=True))
    return 2 if required else 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="gacm")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    tranche = check.add_mutually_exclusive_group(required=True)
    tranche.add_argument("--tranche")
    tranche.add_argument("--tranche-from-head", action="store_true")
    phase = check.add_mutually_exclusive_group()
    phase.add_argument("--pre", action="store_true")
    phase.add_argument("--candidate", action="store_true")
    check.add_argument("--base")
    check.add_argument("--head")
    check.add_argument("--out")
    record = sub.add_parser("record")
    record.add_argument("--tranche", required=True)
    record.add_argument("--out")
    record.add_argument("--result", default="PASS")
    report = sub.add_parser("report")
    report.add_argument("--runs", required=True)
    report.add_argument("--fixture-dir", required=True)
    report.add_argument("--out-dir", default=".")
    guard = sub.add_parser("guard")
    guard.add_argument("--base", required=True)
    guard.add_argument("--head", required=True)
    learn = sub.add_parser("learn", help="turn repeated errors into memory and process rules")
    learning = learn.add_subparsers(dest="learn_command", required=True)
    ingest = learning.add_parser("ingest", help="read controller failure evidence")
    ingest.add_argument("--project", required=True)
    ingest.add_argument("--evidence", required=True)
    shared = learning.add_parser("shared", help="record a confirmed Charter-wide constraint by cause and receipt digest")
    shared.add_argument("--family", required=True)
    shared.add_argument("--evidence-sha256", required=True)
    resolve = learning.add_parser("resolve", help="record the diagnosed cause and prevention")
    for option in ("--id", "--root-cause", "--prevention", "--check"):
        resolve.add_argument(option, required=True)
    learn_check = learning.add_parser("check", help="fail while a repeated error is unresolved")
    learn_check.add_argument("--base")
    review = sub.add_parser("release-review", help="check a production handoff without executing or granting authority")
    review.add_argument("--evidence", required=True)
    review.add_argument("--observed", required=True)
    args = parser.parse_args()
    if args.command == "release-review":
        from .promotion.production import review_files
        result = review_files(Path(args.evidence), Path(args.observed))
        print(json.dumps(result, sort_keys=True))
        return 0 if result["status"] == "READY_FOR_OWNER" else 1
    root = str(Path.cwd())
    if args.command == "learn":
        return learn_main(Path(root), args)
    if args.command == "record":
        destination = Path(args.out or Path(root, "runs", f"{args.tranche}.json"))
        write_record(destination, build_record(args.tranche, {"token_budget": "UNAVAILABLE", "tokens_used": "UNAVAILABLE"}, args.result))
        print(json.dumps({"status": "PASS", "path": str(destination)})); return 0
    if args.command == "report":
        parts = args.runs.split(",") if "," in args.runs else [args.runs.split("-MA-", 1)[0], "MA-" + args.runs.split("-MA-", 1)[1]]
        start, end = parts
        records = [json.loads(Path(root, "runs", f"{item}.json").read_text(encoding="utf-8")) for item in (start, end)]
        markdown, payload = render_report(records, load_fixture(Path(args.fixture_dir)))
        out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
        (out / "report.md").write_text(markdown, encoding="utf-8"); (out / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PASS", "out_dir": str(out)})); return 0
    if args.command == "guard":
        verdict = compare(root, args.base, args.head); print(json.dumps(verdict, sort_keys=True)); return 0 if verdict["status"] == "PASS" else 1
    tranche_id = args.tranche or tranche_id_for_range(root, args.base, args.head)
    spec = json.loads(Path(root, "tranches", f"{tranche_id}.json").read_text(encoding="utf-8"))
    if args.pre:
        verdict = preflight(root, spec)
    elif args.candidate:
        verdict = reviewed_candidate(root, args.base, args.head, spec)
    else:
        verdict = postcheck(root, args.base, args.head, spec)
    payload = json.dumps(verdict.as_dict(), sort_keys=True)
    print(payload)
    if args.out: Path(args.out).write_text(payload + "\n", encoding="utf-8")
    return 0 if verdict.status in {"PASS", "NOT_A_TRANCHE"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
