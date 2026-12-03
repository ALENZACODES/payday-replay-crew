---
inclusion: always
---
# Product

Payday Replay Crew is a Kiro Crew companion to the Payday Replay web app, by
the same author (John Khan, Toronto, Ontario).

- Audience: students and young workers who want to run a Payday Replay analysis
  without opening a browser, in a Crew chat session instead.
- Core loop: the user tells the agent their transactions in plain language, the
  agent assembles the register, runs `replay.py`, and explains the on-time low,
  ghost low, replay moves, and ending balance.
- The app is agent-only: no UI page, no backend, no build step.
- Promise: the numbers produced by this app are always identical to those
  produced by the Payday Replay web app for the same input.
- Privacy: scenarios are processed locally by the agent. No financial data
  leaves the machine.
- Out of scope: bank sync, investing, payments, multiplayer, persistent storage
  of scenarios.
