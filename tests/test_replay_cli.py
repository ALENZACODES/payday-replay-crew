"""Tests for the replay.py CLI tool.

Runs replay.py as a subprocess so the test exercises the full entry-point path,
including sys.path manipulation and argument parsing.

Reference outputs for the sample scenario (payday-replay/docs/sample.json):
  On-time low:  -$85.00   (worst balance, base timeline)
  Ghost low:    -$130.00  (worst balance, ghost timeline with 2-day delay)
  Replay worst: $65.00    (worst balance after the two recommended moves)
  Ending balance: $470.00 (end-of-day on day 30, base timeline)
  Moves: Headphones day 3 → day 11, Equipment day 5 → day 12
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import pytest

# Paths relative to the project root
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REPLAY = os.path.join(_ROOT, "skills", "payday-replay", "replay.py")
_SAMPLE = os.path.join(
    _ROOT, "skills", "payday-replay", "sample.json"
)
_PYTHON = sys.executable


def _run(args):
    """Run replay.py with the given extra arguments; return CompletedProcess."""
    return subprocess.run(
        [_PYTHON, _REPLAY] + args,
        capture_output=True,
        text=True,
    )


# ---------------------------------------------------------------------------
# Happy-path tests against the canonical sample scenario
# ---------------------------------------------------------------------------

class TestSampleScenario:
    @pytest.fixture(scope="class")
    @classmethod
    def result(cls):
        return _run([_SAMPLE])

    def test_exit_code_zero(self, result):
        assert result.returncode == 0, f"stderr: {result.stderr}"

    def test_on_time_low(self, result):
        assert "-$85.00" in result.stdout

    def test_ghost_low(self, result):
        assert "-$130.00" in result.stdout

    def test_replay_worst(self, result):
        assert "$65.00" in result.stdout

    def test_ending_balance(self, result):
        assert "$470.00" in result.stdout

    def test_move_headphones(self, result):
        assert "Headphones" in result.stdout

    def test_move_equipment(self, result):
        assert "Equipment" in result.stdout

    def test_both_move_lines_present(self, result):
        move_lines = [l for l in result.stdout.splitlines() if l.startswith("Move:")]
        assert len(move_lines) == 2

    def test_on_time_label_present(self, result):
        assert "On-time low:" in result.stdout

    def test_ghost_label_present(self, result):
        assert "Ghost low:" in result.stdout

    def test_ending_label_present(self, result):
        assert "Ending balance:" in result.stdout

    def test_ending_balance_says_it_is_the_on_time_original_schedule(self, result):
        line = [l for l in result.stdout.splitlines() if l.startswith("Ending balance:")][0]
        assert "on time, original schedule" in line

    def test_replay_worst_label_present(self, result):
        assert "Replay worst:" in result.stdout


# ---------------------------------------------------------------------------
# Validation-error path
# ---------------------------------------------------------------------------

class TestValidationErrors:
    @pytest.fixture(scope="class")
    @classmethod
    def result(cls):
        bad = {
            "name": "Bad scenario",
            "start_balance": "100.00",
            "horizon_days": 30,
            "ghost_delay_days": 0,
            "transactions": [
                # zero amount, rejected by the engine
                {"id": "oops", "label": "Zero amount", "amount": "0.00",
                 "day": 1, "kind": "fixed"},
            ],
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as fh:
            json.dump(bad, fh)
            path = fh.name
        try:
            return _run([path])
        finally:
            os.unlink(path)

    def test_exit_code_one(self, result):
        assert result.returncode == 1

    def test_error_message_printed(self, result):
        # The engine reports "amount cannot be zero"
        combined = result.stdout + result.stderr
        assert "zero" in combined.lower() or "amount" in combined.lower()


# ---------------------------------------------------------------------------
# Missing-argument path
# ---------------------------------------------------------------------------

def test_no_argument_exits_nonzero():
    result = _run([])
    assert result.returncode != 0


# ---------------------------------------------------------------------------
# No-ghost scenario (ghost_delay_days == 0)
# ---------------------------------------------------------------------------

def test_no_ghost_line_when_delay_is_zero():
    scenario = {
        "name": "No ghost",
        "start_balance": "1000.00",
        "horizon_days": 10,
        "ghost_delay_days": 0,
        "transactions": [
            {"id": "exp", "label": "Expense", "amount": "-100.00",
             "day": 3, "kind": "fixed"},
        ],
    }
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as fh:
        json.dump(scenario, fh)
        path = fh.name
    try:
        result = _run([path])
        assert result.returncode == 0
        assert "Ghost low:" not in result.stdout
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------
# The verdict is always printed (made outside Kiro, after an outside review)
# ---------------------------------------------------------------------------

def _run_with_delay(days):
    with open(_SAMPLE, encoding="utf-8") as fh:
        data = json.load(fh)
    data["ghost_delay_days"] = days
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump(data, tf)
        path = tf.name
    try:
        return _run([path])
    finally:
        os.unlink(path)


def test_sample_prints_replay_clear_verdict():
    out = _run([_SAMPLE]).stdout
    assert "Verdict: REPLAY CLEAR" in out
    assert "Schedules checked: 4, 1 feasible" in out
    assert "Closest option" not in out


def test_dead_end_prints_no_safe_replay():
    r = _run_with_delay(3)
    assert r.returncode == 0
    assert "Verdict: NO SAFE REPLAY" in r.stdout
    assert "Replay worst:   -$30.00" in r.stdout
    assert "Closest option (still short)" in r.stdout
    assert "Move:" not in r.stdout, "a dead end must not present its closest option as a move to make"


def test_ghost_off_and_safe_month_prints_clear():
    data = {"name": "Easy", "start_balance": "900.00", "horizon_days": 30, "ghost_delay_days": 0,
            "transactions": [{"id": "r", "label": "Rent", "amount": "-300.00", "day": 3, "kind": "fixed"}]}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump(data, tf)
        path = tf.name
    try:
        out = _run([path]).stdout
    finally:
        os.unlink(path)
    assert "Verdict: CLEAR" in out


def test_skill_md_only_points_at_files_that_ship_with_the_app():
    text = open(os.path.join(_ROOT, "skills", "payday-replay", "SKILL.md"), encoding="utf-8").read()
    assert "../payday-replay/docs/sample.json" not in text
    assert os.path.exists(os.path.join(_ROOT, "skills", "payday-replay", "sample.json"))
    assert "skills/payday-replay/sample.json" in text


def test_dead_end_closest_option_has_fewest_days_below_zero():
    # Moving Equipment alone and moving both purchases both reach -$30.00. Moving both is below zero
    # for 1 day instead of 3, so the closest option lists both (added outside Kiro, build 13).
    out = _run_with_delay(3).stdout
    assert "Closest option (still short): Headphones  day 3 → day 11" in out
    assert "Closest option (still short): Equipment  day 5 → day 12" in out
