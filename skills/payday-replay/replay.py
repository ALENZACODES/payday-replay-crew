#!/usr/bin/env python3
"""Payday Replay CLI.

Usage:
    python replay.py -                 (scenario JSON on standard input, no file written)
    python replay.py <scenario.json>

Reads a scenario JSON file (same format as sample.json, which sits next to this file),
runs the full Payday Replay engine, and prints:

    On-time low:  <amount>
    Ghost low:    <amount>          (only when ghost_delay_days > 0)
    Move: <label>  day N → day M   (one line per optimizer move, if any)
    Ending balance: <amount> (on time, original schedule, before any move)
    Replay worst:   <amount>
    Verdict: CLEAR, REPLAY CLEAR or NO SAFE REPLAY, then the one line message
    Schedules checked: <n>, <f> feasible

When the verdict is NO SAFE REPLAY the Move lines are labelled "Closest option (still short)"
because no authorized schedule keeps every timeline at or above zero.

Exits with code 1 and prints validation errors when the scenario is invalid.

Engine modules are copied from the Payday Replay web app by John Khan
(../payday-replay/docs/py/) and are used here without modification so that
the numbers produced here are always identical to those produced by the
web app for the same input.
"""
from __future__ import annotations

import json
import sys
import os

# Add the engine package directory to the path so the engine modules can be
# imported as a flat set of names, matching how they import each other.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ENGINE = os.path.join(_HERE, "engine")
if _ENGINE not in sys.path:
    sys.path.insert(0, _ENGINE)

from api import analyze  # noqa: E402  (import after sys.path manipulation)
from model import fmt     # noqa: E402


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    if len(argv) != 1:
        print("usage: replay.py - (scenario JSON on stdin) | replay.py <scenario.json>", file=sys.stderr)
        sys.exit(1)

    path = argv[0]
    try:
        if path == "-":
            # Preferred: the agent pipes the scenario in, so nothing is written to a shared temp folder.
            data = json.load(sys.stdin)
        else:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
    except FileNotFoundError:
        print(f"error: file not found: {path}", file=sys.stderr)
        sys.exit(1)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)

    result = analyze(data)

    if not result["ok"]:
        for msg in result["errors"]:
            print(msg)
        sys.exit(1)

    baseline = result["baseline"]
    on_time = baseline[0]
    ghost = baseline[1] if len(baseline) > 1 else None

    print(f"On-time low:  {fmt(on_time['worst'])}")
    if ghost is not None:
        print(f"Ghost low:    {fmt(ghost['worst'])}")

    rep = result["replay"]
    safe = rep.get("feasible", False)
    for move in rep["moves"]:
        prefix = "Move" if safe else "Closest option (still short)"
        print(f"{prefix}: {move['label']}  day {move['from_day']} \u2192 day {move['to_day']}")

    print(f"Ending balance: {fmt(on_time['ending'])} (on time, original schedule)")
    print(f"Replay worst:   {fmt(rep['worst'])}")
    print(f"Verdict: {result['verdict']}")
    print(result["message"])
    print(f"Schedules checked: {rep['schedules_checked']}, {rep.get('feasible_count', 0)} feasible")


if __name__ == "__main__":
    main()
