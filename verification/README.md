# Crew verification bundle

This folder lets anyone check the Payday Coach skill without a Crew chat and without trusting a screenshot.

Run from the repository root:

```
python scripts/verify_bundle.py
```

It runs `skills/payday-replay/replay.py` on each file in `fixtures/`, once from the file and once piped on standard input, and compares the exact text and exit code with `expected/`. It prints a SHA-256 for each engine file (also saved in `engine-hashes.txt`) and, if the web app repository is cloned next to this one, checks that the engine files are byte for byte the same as the web app's `docs/py`.

| Fixture | What it shows | Expected verdict |
| --- | --- | --- |
| `replay-clear-sample.json` | the web app's sample month, paycheck 2 days late | REPLAY CLEAR, worst $65.00 |
| `no-safe-replay.json` | the same month, paycheck 3 days late | NO SAFE REPLAY, closest option -$30.00 |
| `multiple-paychecks.json` | two jobs late, a benefit that cannot be late | NO SAFE REPLAY, closest option -$300.00 |
| `deposit-outside-window.json` | a paycheck pushed past the last day | CLEAR, the late paycheck is left out |
| `invalid-input.json` | a malformed amount and a day past 30 | errors, exit code 1 |

The same checks run on every push in GitHub Actions (`.github/workflows/crew.yml`).

## What is not verified

The conversation inside Kiro Crew is **untested**. The app is registered and the command line works, but no one has yet run a full chat where the agent collects a month, runs the skill and explains the answer. Nothing in this repository claims otherwise.
