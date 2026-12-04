"""Standard input mode (no temp file), the agent's temp-file instructions, and the verification bundle."""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "payday-replay" / "replay.py"
SAMPLE = ROOT / "skills" / "payday-replay" / "sample.json"


def run(args, **kw):
    return subprocess.run([sys.executable, str(CLI)] + args, capture_output=True, text=True, **kw)


def test_stdin_mode_gives_the_same_output_as_a_file():
    a = run([str(SAMPLE)])
    b = run(["-"], input=SAMPLE.read_text())
    assert a.returncode == b.returncode == 0
    assert a.stdout == b.stdout
    assert "Replay worst:   $65.00" in b.stdout


def test_stdin_mode_writes_nothing_to_the_temp_folder(tmp_path):
    env = dict(os.environ, TMPDIR=str(tmp_path), TEMP=str(tmp_path), TMP=str(tmp_path))
    r = run(["-"], input=SAMPLE.read_text(), env=env, cwd=tmp_path)
    assert r.returncode == 0
    assert list(tmp_path.iterdir()) == []


def test_stdin_mode_rejects_bad_json():
    r = run(["-"], input="{not json")
    assert r.returncode == 1 and r.stderr.startswith("error:")


def test_agent_never_uses_a_fixed_temp_path():
    prompt = json.loads((ROOT / "agents" / "payday-coach.json").read_text())["prompt"]
    assert "/tmp/payday_scenario.json" not in prompt.replace("such as /tmp/payday_scenario.json", "")
    assert "replay.py - <<" in prompt
    assert "mktemp" in prompt and 'rm -f "$f"' in prompt
    skill = (ROOT / "skills" / "payday-replay" / "SKILL.md").read_text()
    assert "replay.py - <<" in skill and "mktemp" in skill


def test_verification_bundle_passes():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify_bundle.py")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "RESULT: PASS" in r.stdout
    assert "Crew chat: NOT TESTED" in r.stdout
