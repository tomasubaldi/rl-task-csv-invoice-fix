# rl-task-csv-invoice-fix

A small **practice task** that shows how I think about authoring a task for a coding agent:
a defect that starts from a stack trace, a reference solution, and a verifier that is
hard to game.

> **Honest scope.** This is a learning project, drafted with AI assistance (Claude) and reviewed
> by me. It is *not* work done for a lab or vendor, it is not a port of a real SWE-bench or
> Terminal-Bench task, and its difficulty has **not** been calibrated against any frontier model.
> The layout is loosely inspired by Terminal-Bench but is not claimed to be compatible with it.

## The task

`environment/app` is a tiny CSV invoice tool. It crashes on a real-looking export
(`ValueError: could not convert string to float: '1,250.50'`). The agent has to fix it
following the rules in [`instruction.md`](instruction.md):

- thousands separators, `$`, and accounting negatives such as `(300.00)`
- empty amounts skipped and counted
- customers grouped ignoring case and surrounding whitespace
- exact decimal arithmetic, one rounding step (half away from zero), never `-0.00`
- bad amounts exit with status 2 and a one-line `error:` message, no traceback

Source of the task: a stack trace plus a reproduction file, the kind of defect-resolution
work that shows up in production.

## Layout

```
instruction.md          what the agent sees
task.yaml               task metadata
environment/            Dockerfile and the buggy app (the starting state)
solution/               golden solution (solve.sh + the three fixed modules)
tests/                  hidden tests, copied in only after the agent finishes
scripts/validate_task.py  local sanity checks for the task itself
```

## Why the verifier is hard to game

- **Black box.** Tests run the real command line in a subprocess and compare JSON output.
- **Hidden and independent.** Expected values come from exact `Decimal` arithmetic inside
  the tests, not from the agent's code. Randomized files (3 seeds, 300 rows each, mixed
  formats) stop an agent from special-casing the sample file.
- **Final-state checks.** `data/sample.csv` is hashed, so the agent cannot "fix" the crash by
  editing the input. An AST check rejects `float()` calls and float literals in the package.
- **Fairness.** Every behaviour that is tested is stated in `instruction.md`.
- **Not already solved, not trivial.** `scripts/validate_task.py` checks that the untouched
  environment fails, that the naive one-line fix (`float(raw.replace(",", ""))`) still fails,
  and that the golden solution passes.

## Run the checks

```bash
python3 scripts/validate_task.py
```

Expected output:

```
[ok] baseline fails
[ok] naive one-line fix still fails
[ok] golden solution passes
```

Requires Python 3.10+ and `pytest`. The `Dockerfile` is provided for packaging, but I have
**not** built it in CI: the checks above run directly on the files.

## Known limits

- Difficulty is not calibrated: no model runs, no pass-rate band measured.
- Only one language (Python) and one task. No long-horizon or multi-file variants.
- The verifier is a pytest file, not a full harness integration.
