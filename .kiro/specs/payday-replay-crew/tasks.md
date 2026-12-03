# Tasks: Payday Replay Crew

## Task 1: Copy engine modules

**Status:** Done

WHEN the developer sets up the project,
THE system SHALL copy `model.py`, `engine.py`, `optimizer.py`, and `api.py`
from `../payday-replay/docs/py/` into `skills/payday-replay/engine/`
SO THAT the CLI tool produces numbers identical to the web app.

Acceptance criteria (EARS):
- WHILE the engine files exist in both locations,
  the MD5 checksums of `model.py`, `engine.py`, `optimizer.py`, and `api.py`
  SHALL match between `skills/payday-replay/engine/` and
  `../payday-replay/docs/py/`.
- THE `engine/` directory SHALL contain an `__init__.py` file.

---

## Task 2: Write `replay.py`

**Status:** Done

WHEN a user runs `python replay.py <file.json>`,
THE system SHALL print the on-time low, ghost low (if applicable), each replay
move, and the ending balance, then exit with code 0.

Acceptance criteria (EARS):
- THE script SHALL print a line containing the on-time low in the form
  `On-time low:  <amount>`.
- WHEN `ghost_delay_days > 0`, THE script SHALL print a line containing the
  ghost low in the form `Ghost low:    <amount>`.
- FOR EACH replay move, THE script SHALL print a line in the form
  `Move: <label>  day <N> → day <M>`.
- THE script SHALL print `Ending balance: <amount>` and
  `Replay worst:   <amount>`.
- WHEN the scenario JSON is invalid, THE script SHALL print each error message
  and exit with code 1.

---

## Task 3: Write `SKILL.md`

**Status:** Done

WHEN an agent's incoming message contains any of the trigger words,
THE skill SHALL load the scenario format, the `replay.py` output format, and
the financial correctness rules into the agent's context.

Acceptance criteria (EARS):
- THE `SKILL.md` front matter SHALL declare triggers including at least
  `payday`, `replay`, `shortfall`, `budget`, `register`, `paycheck`, `ghost`.
- THE skill body SHALL describe the scenario JSON format and
  the output lines produced by `replay.py`.

---

## Task 4: Write `agents/payday-coach.json`

**Status:** Done

WHEN a user opens a chat with the payday-coach agent,
THE agent SHALL guide the user to enter a 30-day register in plain language,
assemble a valid scenario JSON, run `replay.py`, and explain the results.

Acceptance criteria (EARS):
- THE agent definition SHALL set `model` to `auto`.
- THE agent prompt SHALL instruct the agent to ask for missing fields.
- THE agent SHALL list `@kirocrew-core` in its tools.

---

## Task 5: Write `app.json`

**Status:** Done

WHEN Crew installs the app,
THE manifest SHALL register the agent and skill and add a Cmd+K command.

Acceptance criteria (EARS):
- `name` SHALL equal `payday-replay-crew`.
- `version` SHALL equal `0.1.0`.
- `agents` SHALL reference `agents/payday-coach.json`.
- `skills` SHALL reference `skills/payday-replay`.
- `contributes.commands` SHALL contain one entry with `id` `check-a-month`.

---

## Task 6: Write tests

**Status:** Done

WHEN `pytest` runs in the project root,
ALL tests SHALL pass.

Acceptance criteria (EARS):
- `tests/test_replay_cli.py` SHALL assert `-$85.00`, `-$130.00`, `$65.00`,
  `$470.00`, both move labels, and exit code 0 for the sample scenario.
- `tests/test_replay_cli.py` SHALL assert exit code 1 for an invalid scenario.
- `tests/test_manifest.py` SHALL assert kebab-case name, semver version,
  non-empty required fields, and that all declared paths exist inside the app
  root.

---

## Task 7: Write README, LICENSE, .gitignore

**Status:** Done

WHEN a developer clones the repository,
THE project root SHALL contain a README, an MIT LICENSE, and a `.gitignore`.

Acceptance criteria (EARS):
- `README.md` SHALL describe what the app does and how to run the tests.
- `LICENSE` SHALL be MIT, copyright 2026 John Khan.
- `.gitignore` SHALL ignore `__pycache__`, `*.pyc`, `.pytest_cache`, and
  `.venv`.
