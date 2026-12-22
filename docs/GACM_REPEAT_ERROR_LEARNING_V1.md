# GACM Repeated-Error Learning v1

When the same error happens twice in a project, Charter changes both its memory and its process.

| Occurrence | Memory (`memory/repeat_errors.json`) | Process (generated rules in the Red Queen process document) |
| --- | --- | --- |
| First | Recorded as `WATCHING` | No change |
| Second | `ACTION_REQUIRED` | Diagnosis rule added; `governance-regression` fails until it is resolved |
| After `resolve` | `GUARDED`, with root cause, prevention and check | The prevention becomes a standing rule for that project |
| Again after that | `ACTION_REQUIRED` | The failed prevention is named and cannot be reused |

The controller already supplies the Red Queen process document to every native builder, at the Charter commit pinned in the plan. A plan therefore receives new rules once they are merged and the plan pins that commit.

## Commands

Run from the repository root with `PYTHONPATH=src`.

```
python -m gacm learn ingest --project <project> --evidence <proof file or directory>
python -m gacm learn resolve --id RE-... --root-cause "..." --prevention "..." --check "..."
python -m gacm learn check [--base <commit>]
```

`ingest` and `resolve` exit 2 while a repeated error still needs action. `ingest` reads `GACM_INDEPENDENT_FAILURE_V1` receipts and held `GACM_SEQUENTIAL_BATCH_STATE_V1` states and never changes them.

## What counts as the same error

Errors match when the project, failure class and normalized failing test names or error lines match. Paths, numbers and hashes are ignored. Without a recognizable test name or error line, the check identity is compared instead. Differently worded symptoms of one cause are not matched. Reading the same receipt twice counts once.

## Limits

- The repository is public, so raw error text is never stored. Do not put client details in `resolve` text.
- Rules only add checks. They cannot change scope, budget, retries, permissions or approval, and they stay within one project. A person still reviews and merges each change.
- `--check` records the regression check. Independent verification must still confirm that the check exists and catches the error.
- `ingest` is not yet run by `gacm-controller`. Capture after every run, and refusal to start work while a repeated error is unresolved, need a controller change.
