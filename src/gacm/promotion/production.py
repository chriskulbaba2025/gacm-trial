"""Read-only production admission review. Never a signature, deployment or capability."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .models import canonical
from .state_machine import PromotionRollbackStateMachine

# Compare with independent observations. Never infer a production target from a local branch.
FIELDS = {
    "project", "repository", "run_id", "candidate_sha", "candidate_artifact_identity",
    "current_authoritative_sha", "rollback_target_sha", "governance_commit",
    "governance_digest", "controller_sha", "operational_context_id",
    "attachment_digest", "acceptance_digest", "provider_id", "account_identity",
    "endpoint_identity", "environment", "action", "release_id", "rollback_artifact",
}
HEX40 = {"candidate_sha", "current_authoritative_sha", "rollback_target_sha",
         "governance_commit", "controller_sha"}
HEX64 = {"candidate_artifact_identity", "governance_digest", "attachment_digest",
         "acceptance_digest", "rollback_artifact"}


def hold(reason):
    return {"status": "HOLD", "reason": reason, "execution_authorized": False}


def review(evidence, observed):
    if not isinstance(evidence, dict) or not isinstance(observed, dict):
        return hold("INVALID_INPUT")
    scope = evidence.get("release_scope")
    if not isinstance(scope, dict) or set(scope) != FIELDS or scope != observed:
        return hold("PRODUCTION_SCOPE_DRIFT")
    for field, value in scope.items():
        if not isinstance(value, str) or not value.strip() or len(value) > 512 or not value.isprintable():
            return hold("INVALID_IDENTITY")
        if field in HEX40 | HEX64 and not re.fullmatch("[a-f0-9]{%d}" % (40 if field in HEX40 else 64), value):
            return hold("INVALID_DIGEST")
    if scope["environment"] != "production" or scope["action"] not in {"publish", "deploy", "rollback"}:
        return hold("EXACT_PRODUCTION_ACTION_REQUIRED")
    if any(evidence.get(key) != scope[key] for key in (
            "candidate_sha", "candidate_artifact_identity", "current_authoritative_sha",
            "rollback_target_sha", "run_id", "operational_context_id")):
        return hold("CANDIDATE_OR_BASE_MISMATCH")
    if any(evidence.get(key) is not True for key in (
            "authority_continuity", "candidate_identity_matches", "external_action_required",
            "settle_required", "release_unused", "effects_reconciled")):
        return hold("CURRENT_AUTHORITY_AND_UNUSED_RELEASE_REQUIRED")
    if evidence.get("execution_scope") != "SIGNED_LOCAL_BATCH_ONLY" or evidence.get("production_grant") is not None:
        return hold("INVALID_LOCAL_HANDOFF")
    known = evidence.get("known_good_targets")
    rollback = known.get(scope["rollback_target_sha"]) if isinstance(known, dict) else None
    if not isinstance(rollback, dict) or any(rollback.get(k) != scope[k] for k in (
            "project", "repository", "endpoint_identity", "account_identity", "rollback_artifact")):
        return hold("ROLLBACK_NOT_BOUND")
    if rollback.get("sha") != scope["rollback_target_sha"]:
        return hold("ROLLBACK_SHA_DRIFT")
    for key in ("external_provider_request", "external_provider_authority"):
        provider = evidence.get(key)
        if not isinstance(provider, dict) or any(provider.get(k) != scope[k] for k in (
                "provider_id", "account_identity", "endpoint_identity", "environment")):
            return hold("PROVIDER_TARGET_MISMATCH")
    if evidence["external_provider_authority"].get("authorization_scope") != scope["action"]:
        return hold("WRONG_OPERATION")
    verification = evidence.get("verification")
    if not isinstance(verification, dict) or any(verification.get(k) != scope[k] for k in (
            "project", "repository", "run_id", "candidate_sha", "candidate_artifact_identity",
            "acceptance_digest", "attachment_digest", "controller_sha", "governance_digest",
            "governance_commit", "operational_context_id")):
        return hold("ACCEPTANCE_IDENTITY_DRIFT")
    if verification.get("verification_id") != scope["acceptance_digest"] or (
            scope["acceptance_digest"] not in evidence.get("verification_receipt_ids", [])):
        return hold("MISSING_RECEIPT")
    if evidence.get("generalization_contract", {}).get("mode") != "GENERALIZED":
        return hold("FIXTURE_EXCEPTION_DENIED")
    result = PromotionRollbackStateMachine().assess(evidence)
    if not result.eligible:
        return hold(",".join(result.reasons))
    digest = hashlib.sha256(canonical(evidence).encode()).hexdigest()
    return {"status": "READY_FOR_OWNER", "decision_digest": digest, "execution_authorized": False}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON keys")
    return result


def review_files(evidence: Path, observed: Path):
    try:
        if evidence.samefile(observed):
            return hold("DISTINCT_OBSERVATION_REQUIRED")
        def load(path):
            return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                              parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))
        return review(load(evidence), load(observed))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return hold("INVALID_OR_UNAVAILABLE_EVIDENCE")
