---
name: nfl_combo
description: >-
  Use when asked for NFL game-day picks, combo/parlay slips, or /nfl_combo: full
  multi-model + X sweep, adversarial check, live prediction-market pricing,
  scheduled rechecks, and a styled HTML/PDF picks dashboard with live Kalshi
  links.
---
# nfl_combo: NFL game-day combo process

Never place bets. Never post to X or tag anyone publicly unless asked. Use Playbook links, no DraftKings branding. No aggregator EV sites.

1. **Confirm the slate.** ESPN scoreboard `site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=YYYYMMDD`: games, kickoff (ET), spread/total, event ids.
2. **Load sources from the catalog.** `/workspace/model-catalog/` (`catalog_cli.py list --sport NFL`, INDEX.md): every NFL model, props site and X handle, plus the BetBoltWatch X list. Use the FULL list, not a subset.
3. **Run the retrieval package.** `cd /workspace/nfl-models && python3 -m nfl_models run --date YYYY-MM-DD --cache` (see WORKFLOW.md). Pull player props from every props model (ATD, rush, rec, pass yds, receptions, first TD).
4. **Fresh X sweep.** `scripts/x_sweep.py` / free public X search: every catalog handle + BetBoltWatch, tweets under 5h old. Extract actual picks with tweet links into `x_picks.json` and an X-alpha agreement table.
5. **Consensus.** Per side: model count agreeing, average model probability vs vig-inclusive implied. Normal approx (spread SD 13, total SD 13.5); ATD P = 1 - e^(-xTD); first TD = share of game TDs. Add X agreement.
6. **Prediction-market pricing (live, keyless).** `PYTHONPATH=. python3 -m nfl_models.live_markets --run runs/<date> --game AWAY@HOME` maps legs to Kalshi tickers and compares live vs book. Endpoints: Kalshi `api.elections.kalshi.com/trade-api/v2/markets?event_ticker=`; Polymarket Gamma `events?slug=` (`--book` for CLOB order book); Polymarket US `gateway.polymarket.us/v1/markets/aec-<id>/bbo` (trust over Gamma when they disagree).
7. **Pick slips.** Conservative 2-3 leg slips around +250 to +500 from high-confluence legs, plus one first-TD longshot. Mark one TOP PICK. Show break-even vs model chance; flag same-game correlation.
8. **Adversarial pass on every leg.** Latest ESPN news/injuries/lineups (`/summary?event=<id>`), team sites, beat reporters on X, weather, matchup bear case, and Kalshi/Polymarket disagreement. Cut legs that fail; list cuts with reasons.
9. **Deliver** slips, cuts and X picks in chat with tweet links and price timestamps.
10. **Schedule rechecks.** One-off exact routines after the activation/IR news window (about 4 PM ET on game day) and after official inactives (about 90 min before kickoff): confirm or cut legs, refresh live prices. Pause them when done.
11. **Render the dashboard with LIVE market prices.** `cd /workspace/nfl-models && PYTHONPATH=/workspace/nfl-models python3 -m nfl_models.dashboard runs/<date> --game <AWAY@HOME> --verify-links --pdf --copy-to /workspace/dashboards`. Every render re-prices all Kalshi and Polymarket rows live via `nfl_models.live_markets` (stamped 'live h:mm:ss ET'; settled markets show SETTLED WIN/LOSS). If the fetch fails it falls back to the snapshot labelled STALE with its time. Never present snapshot prices as current. Deliver `/workspace/dashboards/nfl-<date>-<TAG>.html` and `.pdf` as attachments (about 3 s). For long jobs use Rex (`rex server start`, `rex new <label> -- <cmd>`, `rex capture -s <label> --trim`).
    **Dashboard style (the default in dashboard.py; keep it):**
    - Light warm-gray page (#f5f4f0), white cards (1px #e3e1db border, 14px radius, subtle shadow). One accent: navy #0f2d52. Green/red only for win/loss and above/below break-even, amber only for stale. No pastel tints, colored side stripes, gradients or emoji. Not bland: keep the cards, pills and bars.
    - Navy hero header with the game, a strip with kickoff/line/moneyline/state, and a LIVE or STALE price-fetch label. The TOP PICK slip goes first at full width with a navy header band, a white TOP PICK label and a 2px navy outline.
    - Each slip: letter tile, big combined odds, break-even/model/Kalshi-live/at-pick bars with a break-even marker, and a verdict line. Each leg: a mini bar (model, implied marker, Kalshi dot) and a solid status label. Tables in white cards with right-aligned tabular numbers; print/PDF matches the screen.
12. **Save and log.** Keep run files in `runs/<date>/`; log new sources, records or notes to the catalog via `catalog_cli.py` and rebuild.
