---
name: payday-replay
description: Teaches the agent the Payday Replay scenario format, the replay.py output format, and the financial correctness rules, so it can run a 30-day cash-flow analysis in chat.
triggers: [payday, replay, shortfall, budget, register, paycheck, ghost, cash-flow, cashflow, low, horizon]
always: false
---

# Payday Replay skill

## What this skill is for

Use this skill whenever the user wants to model 30 days of personal finances,
check a worst-case paycheck-delay scenario, or find the smallest authorized
schedule change that keeps every day above zero.

The numbers come from `skills/payday-replay/replay.py`, which uses the same
engine as the Payday Replay web app by John Khan. Pipe the scenario in on
standard input so nothing is written to disk:

```
python skills/payday-replay/replay.py - <<'PAYDAY_JSON'
{ ...scenario JSON... }
PAYDAY_JSON
```

A file path also works (`replay.py <scenario.json>`). If you need a file, make
it with `mktemp` so the name is unique and only you can read it, and delete it
afterwards. Never use a fixed shared name such as `/tmp/payday_scenario.json`.

---

## Scenario JSON format

Match the bundled `skills/payday-replay/sample.json` exactly. It is inside this app, next to `replay.py`, so the path works wherever the app is installed.

```json
{
  "name": "Student month",
  "start_balance": "540.00",
  "horizon_days": 30,
  "ghost_delay_days": 2,
  "transactions": [
    {"id": "rent",   "label": "Rent share",  "amount": "-350.00", "day": 2,  "kind": "fixed"},
    {"id": "phones", "label": "Headphones",  "amount": "-95.00",  "day": 3,  "kind": "flexible", "alt_day": 11},
    {"id": "food1",  "label": "Groceries",   "amount": "-50.00",  "day": 4,  "kind": "fixed"},
    {"id": "gear",   "label": "Equipment",   "amount": "-100.00", "day": 5,  "kind": "flexible", "alt_day": 12},
    {"id": "bus",    "label": "Transit pass","amount": "-30.00",  "day": 7,  "kind": "fixed"},
    {"id": "pay",    "label": "Paycheck",    "amount": "600.00",  "day": 8,  "kind": "income",   "delayable": true},
    {"id": "food2",  "label": "Groceries",   "amount": "-45.00",  "day": 9,  "kind": "fixed"}
  ]
}
```

### Field rules

| Field             | Required | Notes |
|-------------------|----------|-------|
| `name`            | yes      | Up to 60 characters |
| `start_balance`   | yes      | Dollar string, two decimal places max |
| `horizon_days`    | yes      | Integer, 7 to 60 |
| `ghost_delay_days`| yes      | Integer, 0 to 5 |
| `transactions`    | yes      | List; at most 10 flexible expenses |

### Transaction fields

| Field      | Required | Notes |
|------------|----------|-------|
| `id`       | yes      | Unique short string, no spaces |
| `label`    | yes      | Non-empty, up to 40 characters |
| `amount`   | yes      | Dollar string; negative = expense, positive = income |
| `day`      | yes      | Integer, 1 to `horizon_days` |
| `kind`     | yes      | `"income"`, `"fixed"`, or `"flexible"` |
| `alt_day`  | flexible only | Day the expense is allowed to move to; must differ from `day` |
| `delayable`| income only   | `true` if a ghost delay shifts this deposit |

### Validation rules (engine-enforced)

- Amounts must be exact to the cent; more than two decimal places is rejected.
- Zero amounts are rejected.
- Duplicate `id` values are rejected.
- `kind: "income"` amounts must be positive; expense amounts must be negative.
- Only expenses (`kind: "flexible"`) can have an `alt_day`; income cannot be flexible.
- `horizon_days` must be 7 to 60; `ghost_delay_days` must be 0 to 5.

---

## `replay.py` output format

For the sample scenario above, `replay.py` prints:

```
On-time low:  -$85.00
Ghost low:    -$130.00
Move: Headphones  day 3 → day 11
Move: Equipment  day 5 → day 12
Ending balance: $470.00 (on time, original schedule)
Replay worst:   $65.00
Verdict: REPLAY CLEAR
2 authorized changes lift the worst balance from -$130.00 to $65.00.
Schedules checked: 4, 1 feasible
```

- **On-time low**, worst daily balance in the base timeline (outflows post
  before inflows on the same day).
- **Ghost low**, worst daily balance when every delayable deposit is shifted
  by `ghost_delay_days`; omitted when `ghost_delay_days` is 0.
- **Move** lines, each authorized date shift the optimizer chose; omitted when
  no moves are needed.
- **Ending balance**, balance at the end of the last day of the original schedule with every paycheck on time. It is not the balance after the moves; say so when you report it.
- **Replay worst**, worst balance after the recommended moves are applied.
- **Verdict**, one of `CLEAR`, `REPLAY CLEAR` or `NO SAFE REPLAY`, followed by
  the one line message and how many permitted schedules were checked.

With the sample and a three day delay (`ghost_delay_days` 3) no authorized
schedule is safe, so the tool prints `NO SAFE REPLAY`, labels the line
`Closest option (still short):` with two lines, Headphones day 3 → day 11 and
Equipment day 5 → day 12, and reports a replay worst of `-$30.00`. Several
schedules reach -$30.00; this one is below zero for 1 day instead of 3. Always tell the user the verdict first. Never call a
`NO SAFE REPLAY` result safe, and never describe the closest option as a fix.

When the scenario is invalid, `replay.py` prints the error messages and exits
with code 1. Present each error to the user as a numbered list and offer to fix
them together.

---

## Financial correctness rules

These rules are identical to the Payday Replay web app:

1. All money is stored and computed as integer cents. Never use floats.
2. On any day where outflows and inflows both post, outflows post first. The
   daily low is the balance after outflows and before inflows.
3. The optimizer only moves a flexible expense to its single authorized
   `alt_day`. It never adds, removes, or resizes a transaction.
4. A schedule is feasible only when the worst balance is at or above zero in
   every selected timeline (on-time, and ghost when `ghost_delay_days > 0`).
5. The optimizer evaluates every possible schedule (2^N for N flexible
   expenses, N ≤ 10) and ranks feasible results by: fewest moves, then highest
   worst balance, then smallest total days shifted, then id order.
6. When no feasible schedule exists, the tool reports the schedule with the
   highest worst balance as the closest option.
