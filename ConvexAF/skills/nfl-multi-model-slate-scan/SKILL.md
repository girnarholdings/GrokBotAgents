---
name: NFL multi-model slate scan
description: >-
  Use when asked for NFL model picks, multi-model consensus, or 2-3 leg
  parlays/slips for today's or tonight's NFL games.
---
# NFL multi-model slate scan

If the box has `/workspace/nfl-models`, read its `WORKFLOW.md` first; it is the source of truth for sources and code. Hand the run to a background worker.

## Rules
- Model-backed sources only; no aggregator EV sites. Skip hype/tout accounts with no published number.
- Never invent probabilities: use published projections or a documented normal approximation (spread SD 13, total SD 13.5, anytime TD P = 1 - e^(-expected TDs), first TD = share of game TDs).
- Conservative, high-confluence 2-3 leg parlays, about +300 to +500 before same-game repricing; flag correlation.
- Never post publicly or place bets without explicit approval.

## Steps
1. Confirm the slate for the date. If there is no game "tonight", say so and use the next games. Note inactives timing (1 PM games ~11:30 AM ET, late afternoon ~3 PM, night ~6:50 PM).
2. Run the retrieval package (`python3 -m nfl_models run --date YYYY-MM-DD --cache` from the package folder) to pull every automated model, live odds, splits and openers.
3. Read every model X handle in the workflow file publicly; add numbers to the manual ingest file and re-run. Record silent handles.
4. Consensus per game: model count per side, average model probability vs vig-inclusive implied, sharp signals (handle vs tickets, reverse line moves), stale inputs after inactives.
5. Rank legs by model count, then edge, then prop hit rate. Build 4-5 slips covering anytime TD, rushing, receiving, passing yards, plus one first-TD longshot. Each leg: price, models and values, hit rate, model % vs implied; each slip: combined odds, break-even, rough hit chance.
6. Deliver with fades, passes, a compact source list (used / silent / failed), and timing caveats last. Save the report in the package's runs folder.
