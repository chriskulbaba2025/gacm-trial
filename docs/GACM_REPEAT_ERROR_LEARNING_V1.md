# Charter approach replacement

When work succeeds, leave Charter unchanged. When it fails, classify the cause: product, external condition, or a confirmed Charter approach defect. Product and external evidence stays with its application; it never blocks unrelated work or expands the shared rule set.

For a confirmed Charter approach defect, reproduce the failure, replace the owning policy or implementation, verify the corrected execution path on two isolated applications and a relevant denial case, and retain the exact evidence. Use the existing `gacm learn shared --family ... --evidence-sha256 ...` and `gacm learn resolve` commands to record the verified replacement in the Charter-only ledger. A recurring defect reopens the same family; the latest verified replacement supersedes the failed rule, with history retained. Unresolved shared defects block qualification of a new Charter release, not unrelated application work.

`gacm learn ingest` validates project receipts without changing Charter memory. `gacm learn check` validates synchronized active replacements and historical integrity. Neither command grants approval, consumes a provider budget, nor authorizes production. Preserve the existing signed scope, independent acceptance, known-effect and rollback boundaries.
