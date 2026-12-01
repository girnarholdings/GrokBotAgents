# ConvexAF routines

_Last synced 2026-11-30 10:45 PM ET (America/New_York)._ 1 routine.

| Name | Id | State | Trigger | Last run |
|---|---|---|---|---|
| MNF CAR@TB leg recheck (Nov 30) | `mnf-car-tb-leg-recheck-nov-30` | Paused | Every Nov 30 at 4:15 PM and 7:15 PM ET (cron `15 16,19 30 11 *`, America/New_York) | Succeeded 11/30/2026 7:19:37 PM EST |

**What it does:** re-checks the CAR@TB Monday Night Football slip legs before kickoff: ESPN news, injuries and inactives, live Kalshi / Polymarket prices; swaps or cuts broken legs and reports changes in chat. Paused after the watch finished.

Proposed, not created: an automatic NFL game-day `/nfl_combo` run (awaiting the user's yes).

Notes: one-off routines use an exact cron. A schedule-only routine can't be deleted on a non-user turn, so finished ones are paused.
