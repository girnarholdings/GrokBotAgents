# ConvexAF

Girnar Research's sports-betting research agent (Grok Bot). It builds conservative, high-confluence parlays (about +300 to +500) from many public models, checks every leg adversarially, prices it against live Kalshi / Polymarket markets, and renders a shareable picks dashboard.

**Live pages:** https://girnarholdings.github.io/GrokBotAgents/ConvexAF/

Research only. It never places bets and never posts to X unless asked.

## Folders

| Path | Contents |
|---|---|
| `index.html` | Pages landing: dashboards (newest first) and the model catalog |
| `dashboards/` | Rendered picks dashboards, `YYYY-MM-DD-AWAYHOME.html` |
| `memory/MEMORY.md` | The agent's durable memory: user profile, behavior rules, source libraries |
| `catalog/` | Model / props source catalog: `MODELS.md` (full table + write-up), `INDEX.md` (one-line lookup), `catalog.json` (canonical), `catalog.csv`, `github_repos.csv`, `CHANGELOG.md` |
| `skills/` | `nfl-combo` (the full game-day process) and `nfl-multi-model-slate-scan` |
| `routines/ROUTINES.md` | Scheduled routines and their status |
| `runs/YYYY-MM-DD/` | Run artifacts: report, X-alpha table, picks, Kalshi links, live prices (raw caches omitted) |
| `tools/nfl-models/` | Python retrieval + consensus + live-market + dashboard package |
| `tools/model-catalog/` | `catalog_cli.py` and the catalog builder `src/` |
| `scripts/publish.sh` | Re-syncs everything above from the agent's box and updates the dashboard list |

## Run (on the agent box)

```bash
# 1. retrieve models + consensus
cd tools/nfl-models && python3 -m nfl_models run --date 2026-11-30 --cache
# 2. live keyless Kalshi / Polymarket prices + dashboard (prices fetched at render time)
PYTHONPATH=. python3 -m nfl_models.dashboard runs/2026-11-30 --game CAR@TB --verify-links --pdf
# 3. publish to this repo + Pages
GH_TOKEN=... ConvexAF/scripts/publish.sh 2026-11-30 CARTB
```

Live price endpoints (no key): Kalshi `api.elections.kalshi.com/trade-api/v2`, Polymarket Gamma `gamma-api.polymarket.com`, Polymarket US `gateway.polymarket.us`. ESPN `site.api.espn.com/apis/site/v2/sports/football/nfl/...`.
