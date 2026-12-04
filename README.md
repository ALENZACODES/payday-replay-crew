# Payday Replay Crew

A Kiro Crew companion to [Payday Replay](https://github.com/ALENZACODES/payday-replay) ([live app](https://alenza.dev/payday-replay/)), by John Khan,
Toronto, Ontario. It brings the same 30-day cash-flow analysis into a Crew chat
session so you can check a month without opening a browser.

Tell the **Payday Coach** agent your starting balance and the transactions you
expect over the next 30 days. The agent assembles the register, runs the
analysis, and reports back:

- the worst day on the base timeline (on-time low)
- what happens if your paycheck arrives late (ghost low)
- the smallest date changes that keep every day above zero (replay moves)
- your ending balance after those moves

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
python skills/payday-replay/replay.py path/to/scenario.json
```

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
validation errors, printing each error on its own line.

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
labels, the exit codes, and the no-ghost case.

`tests/test_manifest.py` checks `app.json` against the Kiro Crew manifest
validation rules: kebab-case name, semver version, non-empty required fields,
relative paths that exist inside the app root, and the `check-a-month` command
entry.

## Local install notes

Kiro Crew's publishing guide says a local folder can be installed with `kirocrew app install /absolute/path/to/payday-replay-crew`, or by sending that path to the Crew gateway's `/api/apps/install` route. A local install copies and registers the app and does not run an `onInstall` step. This app needs none: it is a manifest, one agent, one skill and a standard library Python script, with no build and no dependencies beyond Python 3. The store art is `assets/icon.png` (512 by 512, opaque) and `assets/screenshots/main.png`, which is a picture of the command line tool's output on the bundled sample, not a Crew chat. I have not run this install, because `kirocrew` was not available here and getting it uses the Kiro account. After installing, the first thing to try is the Cmd+K command "Check a month", then paste the sample month.

## Installing in Kiro Crew

> **Note.** The app has not been installed in a live Crew gateway. On Dec 3
> 2026 the `kirocrew` command was not on this machine, and the only way to get it
> was `kiro-cli crew`, which downloads Crew and uses the Kiro account. The free
> Kiro plan was already used up and nothing was to be paid for, so I did not run
> it. The app was validated with the test suite (`python -m pytest -q`) and the
> manifest checks in `tests/test_manifest.py` only. The curl commands below are
> the documented install path for when a gateway is available.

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
