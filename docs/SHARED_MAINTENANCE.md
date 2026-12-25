# Charter-wide maintenance and production admission

This applies to every current and future project. The product that exposes a shared fault supplies reproduction evidence. Fix the shared layer that owns the fault. Keep ordinary product defects in that product.

## A single record for each shared cause

After confirming a shared issue, use the existing ledger from the governance checkout. Choose a stable family without client names. Use a digest of a redacted, immutable observation, never a secret, path or customer record.

    python -m gacm learn shared --family FAMILY_NAME --evidence-sha256 DIGEST
    python -m gacm learn resolve --id RECORD_ID --root-cause CAUSE --prevention RULE --check REGRESSION
    python -m gacm learn check --base BASE_COMMIT

A new observation requires action immediately. Re-reading the same observation is idempotent. Recurrence reopens the lesson. Keep the rule and an executable regression together. Cover two unrelated scopes and at least one forbidden path. The existing builder context distributes the generated process document at its pinned revision. GUARDED describes a recorded prevention rule. It does not certify deployment.

## Every governance publication

1. Record the exact reviewed commit, changed files, affected contracts, current installed controller and all affected installations. Scope the work to relevant layers. Resolve outstanding activity through native status. Preserve outstanding effects and budgets.
2. Use the existing governance gate and independent qualification. After publication, confirm exact main and successful hosted checks. Generate the next snapshot once for the shared installation, from a clean checkout of the approved commit.

       python -m gacm.governance.snapshot --authority AUTHORITY_DIRECTORY --approved COMMIT --out NEW_FILE

For a compatible governance-only change (CHARTER.md and MA tranche records), the installed controller can check and install the prepared snapshot once using its common native command:

       node --import tsx src/batch-cli.ts governance-sync GOVERNANCE_CHECKOUT APPROVED_COMMIT NEW_FILE
       node --import tsx src/batch-cli.ts governance-sync GOVERNANCE_CHECKOUT APPROVED_COMMIT NEW_FILE --apply

The second command is authorized protected maintenance only, after approved publication and the first command passes. It acquires the exclusive lock, validates both snapshot bodies and hosted regression on exact main, preserves rollback, and writes a synchronization receipt. Other changes require coordinated installation. Never synchronize in a product builder.

3. Check the complete diff including files outside the snapshot. An unchanged section does not imply compatibility. No launch on stale authority. A changed source list, non-descendant, dirty checkout, unqualified controller or changed executable contract needs explicit reconciliation.
4. Through the authorized protected maintenance operation, take the native exclusive execution lock. Confirm live heads, installed digest and rollback identity again. Back up the snapshot and pointer. Replace together under lock, verify through the native reader and project discovery, restore both on failure and preserve any uncertain state. Never edit existing approvals, grants, batch plans, evidence or counters. A new governance digest requires fresh binding for affected work.
5. Record the actual active identities, common launcher and affected consumers, plus any installation pending refresh. Keep the change partial until applicable installations have evidence. Resume each project from its last accepted checkpoint under its own authority.

## Production handoff

Local batches end with protected completion evidence. They keep both production flags false. Before promising a release, identify the qualified host adapter for each target, the independent evidence producer, owner signing route and recovery path. If missing, report the precise missing capability before spending an attempt.

The adapter must assemble the existing promotion evidence from protected sources. It must independently read the target and candidate instead of copying intended values. Bind the accepted workspace change digest to the exact immutable release commit and artifact. Verify verifier receipts, attachment, current main and installed authority, current provider account, endpoint, rollback and protected effect history. An external action needs exact provider authority. The governing approval must identify the action and distinct release ID. Never accept caller-supplied booleans as proof.

    python -m gacm release-review --evidence EVIDENCE_JSON --observed INDEPENDENT_SCOPE_JSON

Use the existing promotion, provider and generalization gates. READY_FOR_OWNER is an unsigned decision, never execution permission. Owner approval of the exact evidence digest, observed scope, validity interval and action is separate from batch signing. The release controller verifies the distinct GACM_OWNER_PRODUCTION_ACTION_V1 envelope using the registered public key. Local approval records never qualify.

Only a native installed and independently qualified provider adapter may dispatch an automated action. Under the exclusive lock, re-observe target and authority, check revocations and unresolved effects, and reserve the action durably before the first external effect. Use conditional provider operations tied to the observed prior identity. Failed or interrupted actions retain the claim. Reconcile them by readback without resending. Record the observed post-action identity and require independent production verification before completion. Rollback is a separately scoped action to the verified recovery artifact. No automatic deployment authority is introduced by this document.

### Native GitHub branch publication and rollback

The installed controller supplies a shared native GitHub path for every enrolled application. A request is a JSON object with project, batchId, candidateSha, releaseId, targetRef (full refs/heads/ name), action (publish or rollback) and, for rollback, priorReleaseId. The exact commit must reproduce the independently accepted workspace, including final native frozen checks for every tranche. Earlier approved completion evidence is retained and bound by its historical signature and plan digest; the distinct release decision is on current authority. The request does not grant access.

       node --import tsx src/batch-cli.ts release-review REQUEST_JSON
       node --import tsx src/batch-cli.ts release-sign REQUEST_JSON DECISION_DIGEST EXPIRY_UTC
       node --import tsx src/batch-cli.ts release-run REQUEST_JSON
       node --import tsx src/batch-cli.ts release-reconcile PROJECT RELEASE_ID

The interactive owner signs the exact decision and expiry. Publication may trigger the repository's configured hosted production pipeline. The native operator reserves the signed target under the existing lock and uses a conditional ref update; publication must be fast-forward. Rollback must reference the previously independently reconciled release and its known-good target, with its own exact signature. A new release ID cannot bypass an unresolved claim for the same target. The separate reconciliation command performs readback without sending a mutation and records ref identity only. Actual hosted production deployment and client-facing behavior require independent acceptance.

The generic production review contract supports other provider actions, but READY_FOR_OWNER never grants permission. Direct Vercel, Railway, Sanity and other host actions require an independently qualified provider adapter or the established separately owner-authorized operator release process. Do not use local batch flags or this GitHub command as deployment authority for another service. Reuse qualified host adapters across projects; do not create product-specific Charter exceptions.

No operator may substitute mock observations, generated test keys or a local review result for native approval. Until the applicable signer and provider action are qualified together, that action stays on HOLD.

### Git-linked Vercel production verification (all current and future attached applications)

Do not infer an absent Git link or deployment Git source from an abbreviated connector listing. Read the full authenticated provider project and production deployment records through the shared native read-only Vercel commands. The registered local project's own .vercel/project.json provides the non-secret team/project binding; verify against the registered GitHub repository and live team/project, configured production ref, assigned production domains, READY deployment ID, and provider GitSource repository ID/ref/commit. Missing/abbreviated information is UNPROVEN, not LINK_ABSENT. Only an explicit null link in a full project record establishes absence.

    node --import tsx src/batch-cli.ts vercel-link-status PROJECT PRODUCTION_BRANCH
    node --import tsx src/batch-cli.ts vercel-link-record PROJECT PRODUCTION_BRANCH
    node --import tsx src/batch-cli.ts vercel-hosted-settle PROJECT PRODUCTION_BRANCH EXPECTED_SHA EXPECTED_DOMAIN PRIOR_OBSERVATION_DIGEST

These native commands only observe, and optionally retain a content-addressed prior observation in protected proof. They never mutate Vercel, change Git integration, approve a provider cost, sign, or authorize a release. Record the prior deployment ID and exact source commit; previous production may have been promoted from another branch and must not be confused with the current GitHub production branch head. Git SHA equality alone does not prove equivalent hosted rollback. If source diverges, arrange separately admitted exact provider rollback before release; no automatic alias mutation or rollback by inference. Configured production domains, not ephemeral branch aliases, are the continuity scope. Read-only hosting settlement confirms provider identity, source and domain continuity on the new deployment, not client-facing acceptance, security, artifact equivalence, or billing.

For a verified linked repository/production branch, reuse the existing native GitHub release-review/sign/run/reconcile path. Bind the recorded prior observation, exact current hosted rollback identity, approved provider cost envelope and actual candidate proof in the release handoff, obtain the distinct current owner production approval, then independently settle actual hosted deployment and product behavior. This is composition of existing authorities, not a second provider publisher. The host observation is not a cost approval: metered plan or unproven included capacity stays HOLD for a zero-additional-spend release; no new provider charge is allowed. No user-supplied cost boolean or inferred credit suffices. If zero cost cannot be proven, do not trigger a Git push that would build/deploy. An unlinked Vercel project or direct Vercel upload/promote/rollback still requires independently qualified provider operator/adapter and exact owner authority. Never connect Git or change provider settings to work around a hold.

### MA-13 | Bounded linked publication

The zero-additional-spend rule above remains the default. A separate native, signed risk decision may cover one conditional GitHub production publication and its one linked Vercel build. It cannot grant an upgrade, an additional service, an automatic retry, a second build or a direct provider mutation. Keep both local plan flags false. Retain the complete prior observation. A different promoted source ref or SHA alone does not invalidate a verified prior deployment. Git reversal cannot restore a hosted artifact by inference.

Use the existing vercel-link-record for the production branch after activation. Include hosted with exactly observation and qualification in the native publish request. Both values are lowercase SHA-256 digests. The protected operator supplies immutable HOSTED-EVIDENCE-<digest>.json records under protected proof. The digest is over the exact bytes. Keep provider secrets out. Qualification binds the release ID, accepted commit and tree, team, project, GitHub numeric ID, prior deployment, configured domains, observation, measured allocation and one build estimate in USD. Bind separate capacity and recovery readbacks and their underlying independent provider evidence. Require issuer verification of actual billing period, estimated build ceiling, other usage and rollback eligibility. Only an installed, independently qualified evidence producer may supply these files. Never import a local summary as protected proof.

Review the native decision and original protected records together. The owner signs the exact digest interactively before the existing conditional Git push. The recovery instruction is limited to owner routing to the observed prior deployment after confirmed failure, without rebuilding. Any execution of that instruction needs its separate operator admission. No provider rollback, automatic retry or provider setting change is dispatched here. Use release-reconcile on the same release ID. Preserve the claim after disruption. Require a new READY production deployment, exact accepted Git source, same project and team and every configured production domain before resolution. Verify private product behavior separately. Unknown effect means readback only.
