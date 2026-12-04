# Design: Payday Replay Crew

## Overview

The app is **agent-only**: no backend, no UI page, no build step. It contributes
one agent and one skill to Kiro Crew. A `contributes.commands` entry in
`app.json` lets the user open a fresh chat from the Cmd+K bar to check a month.

```
payday-replay-crew/
├── app.json                            ← Crew manifest
├── agents/
│   └── payday-coach.json               ← agent definition
├── skills/
│   └── payday-replay/
│       ├── SKILL.md                    ← skill knowledge file
│       ├── replay.py                   ← CLI entry point
│       └── engine/                     ← engine modules (copied from Payday Replay)
│           ├── __init__.py
│           ├── model.py
│           ├── engine.py
│           ├── optimizer.py
│           └── api.py
├── tests/
│   ├── test_replay_cli.py
│   └── test_manifest.py
├── README.md
├── LICENSE
└── .gitignore
```

## Engine modules

`skills/payday-replay/engine/` contains `model.py`, `engine.py`,
`optimizer.py`, and `api.py` copied verbatim from
`../payday-replay/docs/py/`. The copies are intentional: the CLI tool and the
web app must produce bit-identical results, and keeping them in-tree avoids a
runtime dependency on the web app repo layout.

The `__init__.py` is empty. The modules use relative imports rewritten to work
as a package: `replay.py` adds `engine/` to `sys.path` before importing.

## `replay.py`, CLI entry point

```
usage: replay.py <scenario.json>
```

1. Read the JSON file.
2. Call `api.analyze(data)` from the engine package.
3. If `result["ok"]` is `False`, print each error and exit 1.
4. Otherwise print:
   - On-time low (worst balance in base timeline)
   - Ghost low (worst balance in ghost timeline, if `ghost_delay_days > 0`)
   - Each replay move: label, from day, to day
   - Ending balance (end-of-day on the last horizon day, base timeline)

Output format (dollars, two decimal places, sign-aware):

```
On-time low:  -$85.00
Ghost low:    -$130.00
Move: Headphones  day 3 → day 11
Move: Equipment   day 5 → day 12
Ending balance: $470.00
Replay worst:   $65.00
```

## `payday-coach` agent

The agent uses model `auto`. Its system prompt instructs it to:

1. Help the user build a scenario JSON from plain-language transactions.
2. Validate the JSON using the rules from the engine (call out missing fields).
3. Write the assembled scenario to a temporary file and invoke `replay.py`.
4. Present the results in plain language.
5. Suggest moving flexible expenses to their `alt_day` when that is what the
   replay recommends.

The agent declares `tools: ["@kirocrew-core"]` so it can read and write files
and run shell commands.

## `payday-replay` skill

`SKILL.md` triggers on keywords: `payday`, `replay`, `shortfall`, `budget`,
`register`, `paycheck`, `ghost`. The body tells the agent the scenario JSON
format, the output format of `replay.py`, and the financial correctness rules
(cents, outflow-first posting, feasibility).

## Command Bar entry

```json
{
  "id": "check-a-month",
  "title": "Check a month",
  "subtitle": "Open a Payday Replay chat",
  "icon": "CalendarDays",
  "keywords": ["payday", "budget", "replay", "register"],
  "prompt": "I want to check my next 30 days. Load the payday-replay skill first. Help me list my income and bills, ask me which flexible purchases may move and to which one alternative day, then run skills/payday-replay/replay.py on the finished register and report the numbers it returns without working anything out yourself."
}
```

Changed outside Kiro on Dec 4 2026 (no Kiro session, no money spent): the prompt now says to load the skill, confirm the authorized alternative days, run the tool and report only what it returns.

No `argument` and no `autoSend`, the user reads the prompt before it sends, so
they know what to expect from the conversation.

## Test plan

### `tests/test_replay_cli.py`

Runs `replay.py` on `../payday-replay/docs/sample.json` via `subprocess` and
asserts:

- stdout contains `-$85.00` (on-time low)
- stdout contains `-$130.00` (ghost low)
- stdout contains `$65.00` (replay worst)
- stdout contains `$470.00` (ending balance)
- stdout mentions both moves (Headphones, Equipment)
- exit code 0

Also runs with an invalid scenario and asserts exit code 1.

### `tests/test_manifest.py`

Loads `app.json` and asserts:

- `name` matches `/^[a-z0-9]+(?:-[a-z0-9]+)*$/`
- `version` matches semver `X.Y.Z`
- Required fields (`name`, `version`, `displayName`, `description`) are
  non-empty strings
- Paths in `agents` and `skills` are relative and exist inside the app root
