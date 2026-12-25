# NFL multi-model workflow (repeatable)

Run this the same way every slate. It is the routine behind the Nov 22, Nov 25, and Thanksgiving reports.

## Preferences (do not drift)

- Model-backed sources only. Skip hype / tout accounts that do not publish a number.
- Do **not** skip Sam the Model Man — he is on the trusted list. If he only posted a Discord promo or a non-NFL card, say so and move on.
- No aggregator EV sites (OddsJam, PBA, and similar).
- Do not invent fair probabilities. Every % comes from a published projection, a published win/cover rate, or the documented normal approximation.
- Show honest EV: vig-inclusive implied vs model average, and say when a number is thin or stale.
- Conservative 2–3 leg parlays, target **+300 to +500** before SGP reprice. Mix games when you can. Flag same-game correlation and that the book will shorten an SGP.
- Cite URLs and times. All times in America/New_York (ET).
- Never post to X. Never place bets.
- When writing for the Playbook / user-facing recap, do not lean on DraftKings branding; describe the market as the sportsbook line or “the number.”

## Step 0 — Confirm the slate

Use the ESPN scoreboard for the calendar date (`dates=YYYYMMDD`). If the user said “tonight” and there is no game, say so clearly and use the next NFL games, with kickoff times. Only include games that are actually today, unless you are explicitly rolling to the next slate.

Inactives timing:

- 1:00 PM ET games: about 11:30 AM ET
- 4:25 / 4:30 PM: about 3:00–3:05 PM ET
- Sunday / Thanksgiving night: about 6:50 PM ET

Prioritize the next kickoff when time is short.

## Step 1 — Fetch every source

```bash
cd /workspace/nfl-models
PYTHONPATH=/workspace/nfl-models python3 -m nfl_models run --date YYYY-MM-DD --cache
```

Automated: Armchair Logan (`/api/state`), Sasser, ClosingLine, DRatings, ESPN FPI, Dimers, OddsShark, nfelo (when parseable), RotoWire DK props, DK Network splits, VegasInsider openers.

Then do a **public X read** (do not post) for:

Waldman / MattWaldman, Prediction_Eng, PropSims, MySpariEdge, xEP_Network, Football Gold, Warren Sharp / SharpFootball, TheModelManSam, WhizardData, hedging_henry, TheHandleReport, Jake Venom, Alex Monahan, closinglineus, davidsasser, ArmChairLogan.

Save anything with a number (margin, total, cover %, ATD %, prop projection) into `manual/x_ingest.json` and re-run. If a handle is silent, record “checked, nothing for this slate.”

Also pull official inactives (RotoWire / beat reporters) once they are posted.

## Step 2 — Consensus table, every game

For each game, list every model’s spread, total, and win probability against the live number.

Count models on each side (0.25-point buffer). Average the model cover / over probabilities (SD 13 spread, 13.5 total). Compare to vig-inclusive implied, and note no-vig. Flag:

- handle % vs ticket % (15-point gap)
- reverse line moves (public on one side, the number moves the other way)
- stale inputs (QB changes, inactives after the model timestamp)

Down-weight: DRatings inflated favorites and stale QBs; ClosingLine when it is clearly trailing; any source whose season record you have and is poorly calibrated (call it out). Dimers / nfelo late numbers sometimes just track the market — say so.

## Step 3 — Rank legs, then build 4–5 slips

Rank legs by (1) model count, (2) average edge vs implied, (3) hit rate for props. Drop splits (one model 15+ yards the other side of the line). Drop juiced ATDs where model % is below implied.

Build **4–5 distinct 2–3 leg slips** that, together, cover:

- anytime TD
- rushing yards
- receiving yards
- passing yards
- one first-TD hail mary (a longshot, still model-backed)

Each leg needs: price and time, which models and their values, recent hit rate, model % vs implied. For the parlay: combined odds, break-even, rough hit chance, and the SGP reprice caveat if any legs share a game.

Add fades (public heavy, models disagree) and passes (splits, stale news, juiced favorites).

Prefer legs from the next kickoff when the clock is tight.

## Step 4 — Deliver

Write the report into `runs/<date>/` and a narrative recap for the user. Include a compact source list: used, checked-but-silent, failed / blocked. Timing caveats last.

If the code later lives in GitHub (`girnarholdings/betting-data` or whatever that repo redirects to), open a branch + PR. If push is blocked, leave the package at `/workspace/nfl-models` and say why.

## Armchair Logan (added Nov 26, 2026)

Site: https://football.armchairlogan.workers.dev/

The board is a static shell. `app.js` loads forecasts from:

`GET https://football.armchairlogan.workers.dev/api/state?check=<epoch-ms>`

The payload has `games[].consensus` with `away_score`, `home_score`, `margin`, `total`, `winner`, `status` (`pick` or `provisional`), lineup / news notes, and a public record starting Week 8. Treat `provisional` rows as lower confidence. The operator describes ±0.1 score offsets as cosmetic, not a calibrated improvement.

## Added Nov 30, 2026 (MNF CAR@TB run)

- **nfelo** fetcher rewritten: parses each game card on `/games/`, then the game page for model spread, model vs market win %, spread pick, cover probability and EV. nfelo has the strongest public CLV ledger in `/workspace/model-catalog/catalog.json` — cite its published cover % rather than our SD-13 approximation.
- **Sam's Models** board fetcher (`sams_models`): projected score, model line, pick vs the first line Sam saw. Props and first-TD pages are members-only. Sam's game page says the model tracks the closing line rather than beating it (1,171 games since 2022) — count it, don't over-weight it.
- **Prediction markets** (`nfl_models/prediction_markets.py`, run automatically for the ESPN slate): Kalshi public GET (`/trade-api/v2/markets?event_ticker=<SERIES>-<YYMMMDD><AWAY><HOME>`, series KXNFLGAME / SPREAD / TOTAL / TD / FIRSTTD / RSHYDS / RECYDS / PASSYDS / REC), Polymarket gamma (`/events?slug=nfl-<away>-<home>-<UTC date>`, game lines only) and Polymarket US (`gateway.polymarket.us/v1/search`, moneyline). Output: `runs/<date>/prediction_markets_<AWAY><HOME>.json`. Kalshi ladders are “N+”; X.5 book lines map to ≥X+1 with linear interpolation (noted per leg). Polite 0.4 s delay + 429 retry.
- `scripts/mnf_props.py <date> <AWAY@HOME>` prints every prop with model values, model avg %, book no-vig, and Kalshi %.
- **Adversarial pass (required):** after choosing legs, attack each one — ESPN injuries (`/summary?event=`), depth charts (`sports.core.api.espn.com/.../teams/<id>/depthcharts`), ESPN team news, beat writers on X, weather, line moves, and Kalshi/Polymarket vs book. Cut a leg when the prediction market sits ≥4 pts under the book implied **and** there is a concrete independent bear case.
- Name aliases in `consensus.norm_player` (e.g. Kenneth/Kenny Gainwell). Team→game remap now prefers games with a live price (VegasInsider next-week openers had stolen TB → LAR@TB).
- The X ingest is per slate: archive old posts to `manual/archive/` before adding a new slate.

## X sweep step (added Nov 30, 2026) — run on every slate
Public, read-only X reads with the `x` tools (`search_posts_all`, param `query`). Never post.
1. `python3 scripts/x_sweep.py queries <date> <AWAY@HOME> [hours=5]` builds `from:` batches (each under 1000 characters) from `manual/x_handles.json` (catalog NFL handles of every tier except aggregators, plus the BetBoltWatch list 2117257666732884322) and adds team, player and "first TD"/"anytime" keywords from `manual/x_keywords_<AWAYHOME>.json`.
2. Run each query with start_time = midnight ET and sort_order=recency. Page with `next_token` until a page returns fewer than 25. Also run one keyword search (teams AND model/sim/projection AND players/spread).
3. Write every result-file path to `runs/<date>/x_sweep_files.txt`, then run `python3 scripts/x_sweep.py parse <date> <AWAY@HOME>`. This writes x_sweep_posts.json and the list of silent handles.
4. Hand-extract picks into `runs/<date>/x_picks.json`. Fields: pick, account (add `*` if not in the catalog), url, posted_et, stated_edge, matches_models, tier, under_5h. Label trend posts and analyst posts as such; they are not model numbers. Leave out AI-chatbot replies.
5. Run `python3 scripts/x_sweep.py alpha <date>` to write X_ALPHA.md. Then feed picks where 2 or more accounts agree into slip building and into the adversarial/kill pass. X agreement never overrides a Kalshi/bear-case kill.

## Final step: render the picks dashboard (added Nov 30, 2026)
1. Write `runs/<date>/picks.json`, the curated final state. It holds the slips, leg definitions (player/market/side plus the Kalshi series/strike or ticker, and the Polymarket question), cuts, fades, inactives/news, sources and caveats. Numbers are NOT typed here: model %, prices, implied, Kalshi and Polymarket values are pulled from props_<TAG>.json, prediction_markets_<TAG>.json and run.json. The only exception is a market the pipeline doesn't model (for example first TD); give that one its model value with a source string.
2. Render it:
   `cd /workspace/nfl-models && PYTHONPATH=/workspace/nfl-models python3 -m nfl_models.dashboard runs/<date> --game <AWAY@HOME> --verify-links --pdf --copy-to /workspace/dashboards`
   - The output is `runs/<date>/dashboard.html`: one file, inline CSS, no JS or CDN, and it renders in about 2–3 s including the live Kalshi/Polymarket re-price (see "Live prediction-market prices" below). There is also `dashboard.pdf`, made with headless Chrome. Both are copied to `/workspace/dashboards/nfl-<date>-<TAG>.html/.pdf`.
   - Kalshi links are resolved from the public API as `kalshi.com/markets/<series>/<slug(series title)>/<event>` and cached in `runs/<date>/kalshi_links.json`.
   - `--verify-links` loads each page in headless Chrome. A link counts as verified only if the page's canonical/og:url names that exact event; unknown slugs silently redirect to the current event, so a page title proves nothing. Verification takes about 10 s per event the first time and is then cached. Drop the flag for instant re-renders.
   - Polymarket links: `polymarket.com/event/<UTC-date slug>` for game lines, and `polymarket.us/event/<ET-date slug>` for the moneyline. Player props have no Polymarket market.
   - No sportsbook branding. Call it "the sportsbook line". If book links are ever added, use Playbook links.

## Live prediction-market prices at render time (added Nov 30, 2026, 9:20 PM ET)
The dashboard no longer shows the pick-time snapshot as if it were current. Every render re-prices every Kalshi and
Polymarket row live (keyless, ~2 s for 9 Kalshi events + 1 Gamma event + Polymarket US BBO).
- Module: `nfl_models/live_markets.py` (pattern borrowed from WalrusQuant/Sports-leader-mcp `src/markets/http.ts` + `service.ts`:
  per-host request gap, gzip, 429 Retry-After backoff, `*_dollars` Kalshi fields, Gamma `usId` -> Polymarket US `aec-<usId>/bbo`,
  optional CLOB `POST /books`).
- Endpoints (no key): Kalshi `GET https://api.elections.kalshi.com/trade-api/v2/markets?event_ticker=<E>&limit=1000` (also
  `/markets/<T>`, `/markets/<T>/orderbook`); Polymarket `GET https://gamma-api.polymarket.com/events?slug=<slug>`,
  `POST https://clob.polymarket.com/books`; Polymarket US `GET https://gateway.polymarket.us/v1/markets/aec-<usId>/bbo`.
- Mid = (bid+ask)/2; last trade if one side is empty; settled markets show SETTLED YES/NO (mid 1/0); closed/finalized status shown.
- Each price carries a "live h:mm:ss PM ET" stamp; header pill shows fetch time and live/total counts. If the fetch fails the
  snapshot is used and labelled STALE with its timestamp. `--no-live` forces the snapshot (labelled STALE).
- Outputs: `runs/<date>/prediction_markets_<TAG>_live.json` (dashboard) and `runs/<date>/live_prices.json` (CLI resolver).
- Commands:
  - Render (live by default): `cd /workspace/nfl-models && PYTHONPATH=/workspace/nfl-models python3 -m nfl_models.dashboard runs/<date> --game <AWAY@HOME> --verify-links --pdf --copy-to /workspace/dashboards`
  - Leg -> ticker -> live vs snapshot table: `PYTHONPATH=. python3 -m nfl_models.live_markets --run runs/<date> --game <AWAY@HOME>`
  - Ad hoc: `python3 -m nfl_models.live_markets --tickers KXNFLGAME-26NOV30CARTB-TB` / `--events <EVENT>` / `--poly-slug nfl-car-tb-2026-11-30 [--book]` / `--poly-us nfl-car-tb-2026-11-30`
- Render time measured: 2.2 s HTML (incl. live fetch) + PDF ≈ 3.0 s wall.
- Interpolated ladder legs (e.g. Irving U83.5 between 80+/90+ rungs) show the interpolated live %, while the bid/ask stamp is the
  lower rung's quote (ticker shown).

## Rex terminal (Superlogical) on the box
Installed `rex 0.1.0-preview.26` via the official script `curl -fsSL https://pkgs.superlogical.com/rex/install.sh | sh` (apt repo,
preview channel). No systemd in the box, so start the personal server with `rex server start` (socket under /tmp/xdg-runtime-box-3/rex).
- Run a job in a persistent session: `rex new nfl -c /workspace/nfl-models --keep-open -- bash -lc '<cmd>'`
- Read its screen: `rex capture -s nfl --trim` · send input: `rex send -s nfl '...'` · list: `rex ls` · close: `rex kill nfl`
- Agent guide: `rex skill show`. tmux 3.x is also installed (`/usr/bin/tmux`).

## Dashboard style (default since Nov 30, 2026, 10:08 PM ET)
- Light page (#f5f4f0) with crisp white cards (1px #e3e1db border, 14px radius, subtle shadow). One accent color, deep navy #0f2d52. Green #15803d and red #b42318 are used only for win/loss and above/below break-even, and amber #b45309 only for stale prices. No pastel tints, colored left stripes, gradients or emoji.
- Solid navy hero header shows the game, a 4-cell facts strip (kickoff, line, moneyline, final state) and a LIVE (or STALE) price-fetch chip. The TOP PICK slip comes first at full width, with a navy header band, a white "TOP PICK" label, a 2px navy outline, and legs and summary side by side.
- Each slip card shows a letter tile, big combined odds and probability bars (break-even, model, Kalshi live, at pick) with a break-even tick, plus a verdict line ("clears break-even by X pts", "X pts under" or "Busted"). Each leg has a mini bar (navy fill = model, tick = book implied, dot = Kalshi live in green or red) and a solid status pill (LIVE, SETTLED WIN/LOSS, STALE, closed). Tables sit in white cards, use tabular numbers and have no zebra striping. Print uses zoom .8 on Letter paper and keeps the same look (6 pages tonight).
- Earlier looks are saved as nfl_models/.dashboard_dark_theme.py.bak (dark) and nfl_models/.dashboard_clean_theme.py.bak (plain light).

## Added Dec 3, 2026 (TNF KC@LAR run)
- dashboard.py: game legs accept `"market": "total"` + `"side": "over"/"under"` (model % from consensus avg_p_over, per-model totals) and `"side": "home"/"away"` for spreads (no longer hard-coded to CAR/TB).
- x_sweep.py TEAM_KW now has KC/LAR; keyword file manual/x_keywords_KCLAR.json.
