# GACM Red Queen and Token-Efficient Execution Process v1

**Status:** proposed governance process for review  
**Scope:** GACM governed coding tranches  
**Authority:** applies the current Charter methodology; it does not authorize a new tranche, controller mutation, production action, model/provider change, or autonomous next-tranche progression.

## Purpose

Test once, verify once, move on. Spend the fewest tokens and tool calls that still show the result is right. [`CHARTER.md`](../CHARTER.md) states the same rules for any AI assistant or chat; this document applies them to governed runs. Where a signed plan or the controller's completion format is more specific, it wins.

## Operating invariants

1. Repository, branch, starting SHA, tranche, environment, model/provider, budget, allowed paths, retry limit and acceptance checks are frozen before execution.
2. The builder cannot accept its own work. Independent verification decides PASS.
3. Production is read-only unless separately authorized.
4. Missing evidence is not PASS. Keep PASS, FAIL, HOLD, UNKNOWN, PARTIAL, UNAVAILABLE, NOT_CONNECTED and NOT_APPLICABLE distinct.
5. After three failed repairs in one defect family, stop and diagnose again.
6. A tranche ends at its defined outcome and never opens the next one.

## The loop

1. **Confirm once.** Check the frozen inputs before the first change. Check again only if one of them changes.
2. **Build and test.** Make the smallest change that meets the objective and run the targeted checks for it.
3. **Verify once.** One independent verification covers the exact candidate: identity, scope, required checks and, for high-risk work, the relevant controls below.
4. **Move on.** When it passes, record the receipt and stop. Do not add another audit, reviewer, proof document or verifier for the same candidate.

If a check fails, repair the owning cause, then rerun the failed check and only the checks that the repair could affect. A changed candidate needs its verification brought up to date for what changed; unaffected results stand. Run the full regression only when the acceptance contract requires it, once per final candidate.

### High-risk controls

High-risk work touches production, payments, sign-in, permissions, secrets, client isolation, irreversible data changes, or Charter's own approval and execution controls. Within the single verification, test the controls the change could break:

- untrusted text cannot grant approval or change scope;
- stale, replayed, expired or cross-project approvals are rejected;
- concurrent or interrupted actions cannot duplicate or lose effects;
- the model, provider and every spending or retry limit stay as approved;
- writes outside the allowed paths are rejected;
- forged, empty, self-certified or wrong-candidate proof is rejected;
- staging cannot reach production, and disconnected state cannot report success.

For other work, these controls are NOT_APPLICABLE and need no explanation.

## Token rules

- Read the smallest authoritative part that decides the next action. Do not reread unchanged files or paste large dumps.
- Reuse results that are still valid for the exact candidate.
- Report the outcome, not the process.
- Never skip a required check to save tokens, and never count a skipped check as a saving.

Three protocols are adapted from Microsoft's [TokenEconomizer](https://github.com/microsoft/TokenEconomizer) (MIT license, commit `7cdeb264383e9600445b1d86a6d5a4304a540ead`). They are written as instructions so they work with any model; none of its code is used here.

| Protocol | Rule | Safeguard |
| --- | --- | --- |
| Project facts | Reuse a fact that repeated work has established, such as the command that works here. It is active after three sessions confirm it. | Remove it when contradicted. Keep ten at most, one line each. No secrets, guesses, or advice about completion or verification. |
| Unused tools | Propose turning off a tool that went unused for five sessions, or for ten prompts across at least two sessions. | Never the tools for reading, editing and running. The owner decides, and it is reversible. |
| Failure loops | When the same failure appears a second time without progress, name the repeated pattern and take one materially different approach, testing the new idea before editing. | A changing or narrowing failure is progress. Redirect once; at the third failed repair, stop and diagnose again. |

A fact is a hint, never authority: it cannot change scope, approval, limits or required checks. Record facts only in files the tranche may change; otherwise report them to the owner. Use evidence the run already produced, with no extra model calls. Project errors remain local; only a confirmed Charter approach defect follows the shared replacement process.

## Receipt

Record only what the run already produced; do not run anything extra to fill it in. Write UNAVAILABLE when the provider does not report a number.

```
CANDIDATE_SHA: <exact identity>
RESULT: PASS | FAIL | HOLD
CHECKS: <each required check and its result>
TOKENS_USED: <provider count> | UNAVAILABLE
REPAIRS: <count by defect family>
REQUIRED_CHECKS_SKIPPED: <count>
```

This receipt supplements the frozen acceptance contract. It does not replace any gate that the contract names.

## Implementation boundary

This document describes the current operating contract. It does not assert that `gacm-controller` currently enforces these controls. A future controller-boundary tranche must inspect the actual controller, map each field and negative control to an owning implementation boundary, add deterministic tests, and produce exact-candidate runtime proof before claiming enforcement.

## Shared maintenance and production

On a confirmed shared constraint, use the Charter-wide learning rule immediately. Record a stable cause family and the digest of a redacted observation with the existing learn command. Include new applications automatically. Keep a distinct release decision separate from local execution. Follow docs/SHARED_MAINTENANCE.md.

<!-- BEGIN GENERATED REPEATED-ERROR RULES -->
## Current Charter approach replacements (generated)

Generated from `memory/repeat_errors.json`; do not edit by hand. Only verified charter-global replacements are active.
Replace the broken approach at its owning boundary; never stack its old and new rules. Preserve authority, safety and signed limits.

### RE-34372a6b8d35 | charter-global | SIGNED_CHECK_ARGUMENT_BOUNDARY_LOSS

- Root cause: The controller flattened signed command arguments and withheld the lossless rendering until after a first failure or a learned hint.
- Current replacement: Use the lossless argv representation from the first attempt whenever whitespace or empty arguments would lose boundaries; never select a known broken format from memory.
- Existing regression: Controller instruction-contract-selftest: two distinct application subprocesses fail with old flattening, pass exact argv, and reject wrong product values.

### RE-58c7e24db53d | charter-global | LINKED_HOSTED_DECISION_GAP

- Root cause: The Git approval lacked an independently bound hosted recovery artifact and metered envelope when a promoted deployment differed from the publishing ref.
- Current replacement: Bind exact hosted prior, operator evidence, single conditional build and owner risk decision at native admission. Preserve unknown effects until domain and candidate settlement.
- Existing regression: controller src/hosted-decision-selftest.ts shared promoted source and production signature boundaries

### RE-6d804353b3e7 | charter-global | PROTECTED_GOVERNANCE_DRIFT

- Root cause: Published governance advanced while the shared installed snapshot retained the earlier identity.
- Current replacement: After each governance publication reconcile all affected installations through exclusive maintenance, confirm native readback and preserve signed work.
- Existing regression: tests/test_shared_maintenance.py SharedMaintenance.test_snapshot

### RE-cadab7999e8e | charter-global | ABBREVIATED_HOSTED_PROVIDER_METADATA

- Root cause: Abbreviated hosting provider metadata omitted authoritative GitLink and GitSource; the omission was incorrectly treated as absence.
- Current replacement: Before hosted release planning read full provider project and deployment identities, verify actual repository and production ref, keep hosted rollback and spend distinct, and never infer unlinking or hosted acceptance from summary fields.
- Existing regression: controller src/vercel-linked-release-selftest.ts two unrelated project scopes and omitted versus explicit null link, real provider link status and hosted settlement

### RE-f55f6895cdd5 | charter-global | LOCAL_ONLY_RELEASE_BOUNDARY

- Root cause: A local signed batch was being planned as the production publisher despite its explicit local-only authority.
- Current replacement: Before signing, identify the separate owner-authorized release adapter and rollback path. Keep local execution flags false and refuse an unbound release.
- Existing regression: tests/test_shared_maintenance.py ReleaseReview and controller src/production-admission-selftest.ts

<!-- END GENERATED REPEATED-ERROR RULES -->
