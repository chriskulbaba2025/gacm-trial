# GACM measured autonomy levels v1

MA-3 adds a recommendation-only autonomy policy. The repository variable `GACM_AUTONOMY_LEVEL` is read by CI and defaults to level 0 when missing or invalid. No workflow changes the variable.

Risk is computed from every changed path. Unlisted paths, policy, workflow, schema, tranche, gate, metrics, governance and contract surfaces are high risk. Other `src/gacm/**` paths are medium; ordinary tests and non-governance notes are low. A declared tranche class lower than its computed class fails.

Level 0 requires Chris approval for every class. Level 1 allows low-risk pull requests with green required checks. Level 2 additionally allows medium-risk pull requests. High-risk pull requests always require Chris's approval.

Chris approves in the `autonomy` check itself: open the waiting run, select **Review deployments**, tick `owner-approval`, then **Approve and deploy**. Nothing is deployed. This works on pull requests opened under Chris's own account, which GitHub does not allow a normal review to approve. A new push starts a new run and needs a new approval. Reviews by other accounts do not count, because anyone can review a public repository.

Setup, once: in Settings > Environments, create `owner-approval`, add `chriskulbaba2025` as a required reviewer, and leave "Prevent self-review" off. Without this the check fails.

Agents must never approve this gate. GitHub records the approving account, not whether a person or a tool used it, so an agent holding Chris's full GitHub login could technically approve. Do not give agents that access.

Reports recommend `HOLD`, `PROMOTE`, or `DEMOTE`; they never change the level. UNKNOWN escapes and discrepancies block promotion. Trivial runs of 20 or fewer changed lines, excluding `runs/`, do not count.
