---
inclusion: always
---
# Tech

- Python 3 standard library only for the CLI tool and engine modules.
- Engine modules (`model.py`, `engine.py`, `optimizer.py`, `api.py`) are
  copied verbatim from `../payday-replay/docs/py/`. Do not modify them.
- `replay.py` adds `skills/payday-replay/engine/` to `sys.path` before
  importing any engine module.
- Tests use pytest. Run `/tmp/kiroween-build/venv/bin/python -m pytest -q`
  before every change.
- No Node, no npm, no build step, the app has no UI.
- Financial correctness rules are identical to the Payday Replay web app:
  integer cents, outflows before inflows, exact optimizer.
