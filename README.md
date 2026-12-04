# Payday Replay Crew

[![Crew checks](https://github.com/ALENZACODES/payday-replay-crew/actions/workflows/crew.yml/badge.svg)](https://github.com/ALENZACODES/payday-replay-crew/actions/workflows/crew.yml)

A Kiro Crew companion to [Payday Replay](https://github.com/ALENZACODES/payday-replay) ([live app](https://alenza.dev/payday-replay/)), by John Khan,
Toronto, Ontario. It brings the same 30-day cash-flow analysis into a Crew chat
session so you can check a month without opening a browser.

Tell the **Payday Coach** agent your starting balance and the transactions you
expect over the next 30 days. The agent assembles the register, runs the
analysis, and reports back:

- the worst day on the base timeline (on-time low)
- what happens if your paycheck arrives late (ghost low)
- the smallest date changes that keep every day above zero (replay moves)
- your ending balance, which is the on-time ending balance of the original schedule before any move

The numbers are produced by the same Python engine used in the web app. The
engine modules live in `skills/payday-replay/engine/` and are copied verbatim
from the Payday Replay repository by the same author so the results are
identical for the same input.

## Project layout

```
payday-replay-crew/
├── app.json                            Kiro Crew manifest
├── agents/
│   └── payday-coach.json               agent definition
├── skills/
│   └── payday-replay/
│       ├── SKILL.md                    skill knowledge file
│       ├── replay.py                   command-line entry point
│       ├── sample.json                 bundled sample scenario
│       └── engine/                     engine modules (see note below)
│           ├── __init__.py
│           ├── model.py
│           ├── engine.py
│           ├── optimizer.py
│           └── api.py
├── tests/
│   ├── test_replay_cli.py
│   └── test_manifest.py
├── .kiro/
│   ├── specs/payday-replay-crew/       requirements, design, tasks
│   └── steering/                       product and tech rules
├── README.md
├── LICENSE
└── .gitignore
```

**Engine note.** The four files in `skills/payday-replay/engine/` come
from the Payday Replay repository (`docs/py/`) by the same author. They are not
modified here. If you update the web app engine, copy the new versions into
`engine/` and rerun the tests.

## Running the CLI tool directly

```
python skills/payday-replay/replay.py - < path/to/scenario.json   # standard input, nothing written to disk
python skills/payday-replay/replay.py path/to/scenario.json
```

The Payday Coach agent uses the standard input form, so a month never sits in a
shared temp folder. If it ever needs a file it makes a private one with
`mktemp` and deletes it afterwards.

The scenario JSON format matches `skills/payday-replay/sample.json` (the
canonical sample bundled in this repo):

```json
{
  "name": "Student month",
  "start_balance": "540.00",
  "horizon_days": 30,
  "ghost_delay_days": 2,
  "transactions": [
    {"id": "rent",   "label": "Rent share",  "amount": "-350.00", "day": 2, "kind": "fixed"},
    {"id": "pay",    "label": "Paycheck",    "amount": "600.00",  "day": 8, "kind": "income", "delayable": true},
    {"id": "phones", "label": "Headphones",  "amount": "-95.00",  "day": 3, "kind": "flexible", "alt_day": 11}
  ]
}
```

The tool exits with code 0 on success and code 1 when the scenario has
validation errors, printing each error on its own line. After the numbers it
prints the verdict (`CLEAR`, `REPLAY CLEAR` or `NO SAFE REPLAY`), the one line
message and how many permitted schedules were checked. With a three day delay
on the sample the verdict is `NO SAFE REPLAY`, and the move is labelled
`Closest option (still short)` so it is never read as a fix.

## Running the tests

The test suite requires Python 3 and pytest. Install pytest if needed:

```
pip install pytest
```

Then run from the repo root:

```
python -m pytest -q
```

`tests/test_replay_cli.py` runs the CLI on the sample scenario and checks the
four reference values (-$85.00, -$130.00, $65.00, $470.00) plus both move
labels, the exit codes, the no-ghost case and the verdict line (including
NO SAFE REPLAY with a three day delay). The suite has 58 tests: 46 written with
Kiro and 12 added outside Kiro (the verdict line, the ending balance wording, a check that the
bundled engine files match the web app's, standard input mode, the agent's temp file rules, the
verification bundle and the closest option tie break). One of them skips when the web app repository
is not cloned next to this one, so a lone clone shows 57 passed and 1 skipped.

## Verification bundle

`python scripts/verify_bundle.py` reruns five fixtures in `verification/fixtures` (a clear replay,
NO SAFE REPLAY, two jobs and a benefit, a paycheck pushed past the last day, and a bad input) from a
file and from standard input, compares the exact output with `verification/expected`, and prints the
engine hashes. See [verification/README.md](verification/README.md). GitHub Actions runs it and the
tests on every push. The workflow checks out the web app at a fixed commit (38ccd21, Build 14), not
its main branch, so the comparison cannot drift. The chat inside Kiro Crew is still untested.

Build 14 copied the web app's engine again. It now also has a payday stress test and a minimum cash
cushion (`api.stress_test`, `min_buffer`); the coach's command line does not use them yet, so its
output for every fixture is unchanged.

`tests/test_manifest.py` checks `app.json` against the Kiro Crew manifest
validation rules: kebab-case name, semver version, non-empty required fields,
relative paths that exist inside the app root, and the `check-a-month` command
entry.

## Local install notes

Kiro Crew's publishing guide says a local folder can be installed with `kirocrew app install /absolute/path/to/payday-replay-crew`, or by sending that path to the Crew gateway's `/api/apps/install` route. A local install copies and registers the app and does not run an `onInstall` step. This app needs none: it is a manifest, one agent, one skill and a standard library Python script, with no build and no dependencies beyond Python 3. The store art is `assets/icon.png` (512 by 512, opaque) and `assets/screenshots/main.png`, which is a picture of the command line tool's output on the bundled sample, not a Crew chat. The install and enable steps were run in a throwaway home folder (see Installing in Kiro Crew below). After installing, the first thing to try is the Cmd+K command "Check a month", then paste the sample month.

## Installing in Kiro Crew

> **What was checked, and what was not (Dec 4 2026).** I installed the
> standalone Kiro Crew command line (`kirocrew` 0.14.1) into an isolated home
> folder, with no sign in and no Kiro credits, and ran `kirocrew doctor`.
> `kirocrew app install` accepted this folder, and after I trusted this one app in
> that isolated configuration, `kirocrew app enable` reported `Agents registered: 1`
> and `Skills registered: 1`. The coach agent's spec was written, the installed
> skill ran on the bundled sample and printed the same numbers as the web app, and
> the four installed engine files have the same SHA-256 as the web app's. The
> output is saved in `evidence/crew-install-check-2026-12-04.txt`. One thing to know:
> an earlier try failed to register the agent because that install sat under `/tmp`,
> and Kiro Crew refuses to write agent specs from a checkout in the system temp
> folder. Install it from a normal folder. What was not verified: I never opened a
> chat, because that needs a signed in Kiro account and credits and nothing was to
> be paid for. So this is an install, registration and command line check, not a
> chat test. The command line tool itself is covered by `tests/test_replay_cli.py`.

```bash
kirocrew app install /absolute/path/to/payday-replay-crew
kirocrew app enable payday-replay-crew
```

Crew refuses third party apps by default. Trust this one app from the dashboard's
App Store, or run `kirocrew config set agent.apps_trusted '["payday-replay-crew"]'`.
The gateway route works too:

```bash
curl -X POST http://localhost:5476/api/apps/install \
  -H 'Content-Type: application/json' \
  -d '{"source": "/path/to/payday-replay-crew"}'

curl -X POST http://localhost:5476/api/apps/payday-replay-crew/enable
```

After enabling, open the Cmd+K bar and type **Check a month** to start a
Payday Replay conversation.

## License

MIT. See [LICENSE](LICENSE).
