# Requirements: Payday Replay Crew

## Introduction

Payday Replay Crew is a Kiro Crew companion app to the Payday Replay web tool.
It lets a user enter a 30-day register in chat, runs the same exact optimizer
used by the web app, and reports the on-time low, the ghost low, the replay
moves, and the ending balance, all inside a Crew conversation, with no browser
required.

The money rules are identical to the Payday Replay web app. The Python engine
modules are copied from that project by the same author.

## Glossary

- **Register**: ordered list of transactions covering up to 30 days.
- **Scenario**: a JSON object with `start_balance`, `horizon_days`,
  `ghost_delay_days`, and `transactions`, matching `docs/sample.json` in the
  Payday Replay repo.
- **On-time low**: worst daily balance in the base (no-delay) timeline.
- **Ghost low**: worst daily balance when every delayable deposit is shifted by
  `ghost_delay_days`.
- **Replay move**: an authorized date shift (flexible expense moved to its
  `alt_day`) that makes the worst balance non-negative in every timeline.
- **Ending balance**: balance at end of day on `horizon_days` in the base
  timeline.

## Requirement 1: Chat-driven register entry

**User Story:** As a user, I want to tell the agent my transactions in plain
language so that I do not have to open a web browser.

### Acceptance Criteria

1. WHEN a user sends a list of transactions in chat THE Agent SHALL assemble
   them into a valid scenario JSON object.
2. THE Agent SHALL ask clarifying questions WHEN a required field (amount, day,
   label) is missing.
3. THE Agent SHALL accept amounts in plain dollars ("$95", "95.00") and
   interpret negative amounts as expenses, positive as income.
4. THE Agent SHALL confirm the assembled scenario with the user before running
   the analysis.

## Requirement 2: Scenario analysis

**User Story:** As a user, I want the agent to run the full Payday Replay
analysis on my register so that I see on-time low, ghost low, replay moves, and
ending balance.

### Acceptance Criteria

1. WHEN the user confirms a scenario THE Agent SHALL invoke the
   `payday-replay` skill to run `replay.py` with the scenario JSON.
2. THE Skill SHALL output the on-time low, ghost low (if `ghost_delay_days > 0`),
   the replay moves (if any), and the ending balance.
3. THE values reported SHALL be numerically identical to those produced by the
   Payday Replay web engine for the same input.
4. WHEN the scenario has validation errors THE Skill SHALL surface the error
   messages returned by the engine without altering them.

## Requirement 3: CLI tool correctness

**User Story:** As a developer, I want a command-line tool that replicates the
web engine so that I can test scenarios in a terminal.

### Acceptance Criteria

1. `replay.py` SHALL accept a path to a scenario JSON file as its sole
   positional argument.
2. `replay.py` SHALL print the on-time low, the ghost low (when
   `ghost_delay_days > 0`), every replay move, and the ending balance.
3. `replay.py` SHALL exit with code 1 and print the validation errors when the
   scenario is invalid.
4. `replay.py` SHALL use only Python 3 standard library plus the engine modules
   copied from the Payday Replay repo.

## Requirement 4: Exact financial correctness

**User Story:** As a user, I want the numbers to match the web app exactly so
that I can trust the chat analysis.

### Acceptance Criteria

1. All amounts SHALL be stored and computed as integer cents internally.
2. Outflows SHALL post before inflows on the same day.
3. The optimizer SHALL evaluate every authorized schedule (2^N for N flexible
   expenses, N ≤ 10).
4. A schedule SHALL be feasible only WHEN the worst balance is at or above zero
   in every selected timeline.
5. THE tool SHALL reproduce the reference outputs for the sample scenario:
   on-time low -$85.00, ghost low -$130.00, replay worst $65.00, ending
   balance $470.00.

## Requirement 5: Validation

**User Story:** As a user, I want clear errors when my register has a mistake so
that I never get a silent wrong answer.

### Acceptance Criteria

1. THE tool SHALL reject scenarios with duplicate IDs, empty labels, zero
   amounts, or days outside the horizon.
2. THE tool SHALL reject flexible deposits and flexible expenses without an
   `alt_day`.
3. WHEN validation fails THE tool SHALL print each error on its own line and
   exit with code 1.

## Requirement 6: App manifest

**User Story:** As a Crew user, I want to install the app from the Cmd+K bar so
that I can start a payday chat in one keystroke.

### Acceptance Criteria

1. `app.json` SHALL declare one agent (`payday-coach`) and one skill
   (`payday-replay`).
2. `app.json` SHALL have a `contributes.commands` entry that opens a chat with
   a prompt to check a month.
3. The manifest `name` SHALL be `payday-replay-crew`, `version` SHALL be
   `0.1.0`, and all required fields SHALL be non-empty strings.
