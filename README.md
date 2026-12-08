# ERP catalog automation demo

The ERP says a save was accepted. Did the requested fields actually change?

This Python demo shows a batch catalog workflow with explicit approval, read-back verification, an audit log, and rollback. It uses fictional products and an in-memory ERP simulator. It runs with Python 3.10+ and has no dependencies.

## Reproduce a silent save mismatch

```sh
python demo.py --approve --simulate-mismatch --rollback
```

1. The program logs the proposed changes and records approval before writing.
2. Both saves return `accepted`. For `DEMO-102`, the name changes but the simulator silently ignores the requested category.
3. The workflow reads the record back. It logs a `mismatch` with the expected and observed values, even though the save was accepted.
4. Rollback restores and verifies both original records. The process still exits with code 1 so the original verification failure remains visible to a caller.

## Other paths

| Command | Result |
| --- | --- |
| `python demo.py` | Preview the batch and make zero writes. |
| `python demo.py --approve` | Apply the batch and verify both records. |
| `python demo.py --approve --rollback` | Apply, verify, then restore both records. |

Each output line is a JSON audit event. Redirect stdout to a file to keep the trace. The simulation resets on every run, so approval, execution, and optional rollback happen in a single invocation. Exit code 0 indicates no verification or rollback failures, 1 indicates a verification mismatch, and 2 indicates a rollback or command-line error.
