# GACM Red Queen and Token-Efficient Execution Process v1

**Status:** proposed governance process for review  
**Scope:** GACM governed coding tranches  
**Authority:** additive to the frozen GACM methodology; it does not authorize a new tranche, controller mutation, production action, model/provider change, or autonomous next-tranche progression.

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
- Retry only for a new reason. The same output twice means diagnose, not repeat.
- Keep only the tools and context the task needs.
- Report the outcome, not the process.
- Never skip a required check to save tokens, and never count a skipped check as a saving.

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

This document provides an additive operating contract. It does not assert that `gacm-controller` currently enforces these controls. A future controller-boundary tranche must inspect the actual controller, map each field and negative control to an owning implementation boundary, add deterministic tests, and produce exact-candidate runtime proof before claiming enforcement.
