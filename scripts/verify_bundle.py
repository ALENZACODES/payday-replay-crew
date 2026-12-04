#!/usr/bin/env python3
"""Reproducible check of the Crew skill without a Crew chat.

Runs skills/payday-replay/replay.py on every scenario in verification/fixtures, both from a file and
piped on standard input, and compares the exact output and exit code with verification/expected.
It also prints a SHA-256 for each engine file and, when the web app repository sits next to this one
(../payday-replay), confirms the files are byte for byte the same as the web app's docs/py.

    python scripts/verify_bundle.py            check, exit 1 on any difference
    python scripts/verify_bundle.py --write    rewrite verification/expected and engine-hashes.txt

What this does not check: the conversation inside Kiro Crew. That has not been tested.
"""
from __future__ import annotations

import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "payday-replay" / "replay.py"
FIX = ROOT / "verification" / "fixtures"
EXP = ROOT / "verification" / "expected"
ENGINE = ROOT / "skills" / "payday-replay" / "engine"
WEB = ROOT.parent / "payday-replay" / "docs" / "py"
ENGINE_FILES = ("model.py", "engine.py", "optimizer.py", "api.py")


def run_cli(path: pathlib.Path, stdin: bool) -> str:
    args = [sys.executable, str(CLI), "-" if stdin else str(path)]
    p = subprocess.run(args, input=path.read_text() if stdin else None, capture_output=True, text=True, timeout=60)
    return p.stdout + (p.stderr if p.returncode else "") + f"exit {p.returncode}\n"


def hashes() -> str:
    lines = []
    for name in ENGINE_FILES:
        h = hashlib.sha256((ENGINE / name).read_bytes()).hexdigest()
        lines.append(f"{h}  skills/payday-replay/engine/{name}")
    return "\n".join(lines) + "\n"


def main() -> int:
    write = "--write" in sys.argv
    bad = 0
    for fx in sorted(FIX.glob("*.json")):
        from_file, from_stdin = run_cli(fx, False), run_cli(fx, True)
        if from_file != from_stdin:
            print(f"DIFFERENT  {fx.name}: file and stdin runs disagree")
            bad += 1
        exp = EXP / (fx.stem + ".txt")
        if write:
            exp.write_text(from_file)
            print(f"wrote      {exp.relative_to(ROOT)}")
        elif not exp.exists() or exp.read_text() != from_file:
            print(f"MISMATCH   {fx.name}")
            bad += 1
        else:
            print(f"ok         {fx.name} (file and stdin)")
    h = hashes()
    hp = ROOT / "verification" / "engine-hashes.txt"
    if write:
        hp.write_text(h)
    elif hp.read_text() != h:
        print("MISMATCH   engine-hashes.txt")
        bad += 1
    print(h, end="")
    if WEB.is_dir():
        same = all((ENGINE / n).read_bytes() == (WEB / n).read_bytes() for n in ENGINE_FILES)
        print("engine matches ../payday-replay/docs/py" if same else "ENGINE DIFFERS from ../payday-replay/docs/py")
        bad += not same
    else:
        print("web app repository not next to this one; engine comparison skipped")
    print("Crew chat: NOT TESTED. This bundle checks the skill's command line only.")
    print("RESULT:", "PASS" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
