# nfl-models

Structured retrieval and consensus for NFL game and prop models. Built so the Thanksgiving / Sunday workflow can be rerun with one command.

```bash
cd /workspace/nfl-models
PYTHONPATH=/workspace/nfl-models python3 -m nfl_models run --date 2026-11-26 --cache
```

Writes `runs/<date>/run.json` and `runs/<date>/report.md`. Failing sources are skipped and logged; they do not abort the run.

See `WORKFLOW.md` for the full repeatable process, ranking rules, and user preferences.

## Sources

| Source | Mode | What we take | Endpoint / page |
|---|---|---|---|
| **Armchair Logan** | API | Game scores, margin, total | `https://football.armchairlogan.workers.dev/api/state?check=<ts>` (discovered from `app.js`) |
| Sasser | scrape | Game projections + player props (with 80% error bands and hit rates) | davidsasser.com/nfl and `/nfl/props` |
| ClosingLine.us | scrape | Sim win %, line, total; player medians + TD expectations | closingline.us/nfl and `/players` |
| DRatings | scrape | Win %, projected scores / total | dratings.com/predictor/nfl-football-predictions/ |
| ESPN FPI | API | Matchup predictor win %; DraftKings lines from the game summary | ESPN site API scoreboard + summary |
| Dimers | scrape | Win % and fair line | dimers.com/bet-hub/nfl/schedule |
| OddsShark / Covers computer | scrape | Predicted scores | oddsshark.com/nfl/computer-picks |
| nfelo | scrape | Ratings-implied margin when a slate is parseable | nfeloapp.com |
| RotoWire DK feed | scrape | Live DraftKings prop lines and ATD / first-TD prices | rotowire.com/betting/nfl/player-props.php |
| DK Network splits | scrape | Handle / tickets, current DK numbers, line-move notes | dknetwork.draftkings.com/...betting-splits |
| VegasInsider | scrape | Openers (best-effort grid parse) | vegasinsider.com/nfl/odds/las-vegas/ |
| X accounts (manual) | manual / semi-structured | Waldman, Prediction_Eng, MySpariEdge, PropSims, xEP, Football Gold, Warren Sharp, Sam the Model Man, WhizardData, hedging_henry, TheHandleReport, Jake Venom, Alex Monahan | Write posts into `manual/x_ingest.json` after a public X read. The CLI does not call X. |

Aggregator EV sites (OddsJam, PBA, and similar) are out of scope on purpose.

## Schema

Every game model returns `source, fetched_at, game_id (AWAY@HOME), home, away, spread_proj (home margin, + = home favored), total_proj, home_win_prob`.

Every player prop returns `player, team, market` in `{pass_yds, rush_yds, rec_yds, receptions, atd, first_td}`, plus `projection` and `prob` when the source publishes one.

## Consensus math

- Spread cover probability: normal CDF, SD 13.
- Total: normal CDF, SD 13.5.
- Props: Sasser 80% bands when present (`sd = (upper-lower)/2.563`); otherwise heuristic SDs (pass 45, rush 28, rec 24, receptions 1.6).
- Anytime TD: `1 - exp(-expected TDs)` when a source gives a TD expectation (ClosingLine).
- First TD: share of expected game / team TDs (applied in the write-up; the raw `atd` probability is what the scraper stores).
- Edges are versus vig-inclusive implied probability. No-vig figures are also stored.
- Sharp flags: handle % vs ticket % gaps of 15+ points, plus recorded line moves.

Auto-built parlays are a starting list. Curate the final 4–5 slips (correlation, injuries, stale QB/injury inputs) using `WORKFLOW.md`.
