# Sports betting model & props catalog

_Generated 2026-11-30 3:17 PM ET (America/New_York). Canonical machine-readable file: `catalog.json` (schema_version 1.1). Also: `catalog.csv`, `catalog.xlsx`, `github_repos.csv`, `INDEX.md`. Lookup / edit CLI: `python3 /workspace/model-catalog/catalog_cli.py` (see `README.md`)._

Focus sports: **NBA, NFL, NHL, CFB, CBB**. Entries are model-backed projection or rating sources, plus the data platforms needed to build one. Cross-book +EV aggregators (OddsJam, PBA-style screens) are listed only as **aggregator - excluded** and are not in the model pipeline.

**Record-keeping rule:** ATS, win %, ROI, and CLV figures appear only when copied from a cited URL on a stated date. Otherwise the field is `unverified` or `not public`. Self-reported ledgers are labeled separately from third-party trackers (CFBPicker / Action Network / BetStamp / Pikkit). Almost no Action / BetStamp / Pikkit-verified CLV was found for these sources. Break-even at −110 is 52.4%.

## Snapshot

- **81** entries total (79 excluding aggregators).
- **In our current pipeline:** 25. **With a GitHub repo:** 19. **GitHub repos documented:** 26.
- **Counts by sport** (an entry can count in more than one sport; aggregators omitted): NFL 45, CFB 32, NBA 36, CBB 21, NHL 18.
- CFBPicker board copied 2026-11-25 (2026 Wk 1–16, 500 FBS games). nfelo / Sam / Prediction Engine / MoneyPuck pages copied 2026-11-28. NBACapital audit 2026-11-22.

## Best to learn from

Ranked by *strength of public, citable evidence* for beating a market (CLV or ATS-vs-close), then by how much the method teaches, even when the author publishes accuracy rather than a betting ledger. High self-reported ATS on a small sample ranks below a long CLV ledger. CFBPicker is a tracker, not a model — it is listed because it is the best public report card for CFB models.

| Rank | Source | Why study it | Citable evidence (date seen) | Verification |
| ---: | --- | --- | --- | --- |
| 1 | nfelo | Longest public NFL CLV / ATS-vs-close ledger. Market-regressed Elo with QB and preseason win-total priors. The template for how to keep score. | Header: SU 66.79%; ATS vs open 56.93%; ATS vs close 54.86%; +200.5u since 2009; mean CLV 5.84%/play; MAE 10.1. 2026 close: 54.4% (59 bets, +2.4u). 2025 close 52.4% (103 bets). 2024 close 48.1% (−9.6u). Source: https://www.nfeloapp.com/games/nfl-model-performance/ (2026-11-28). | self-reported (not BetStamp/Action/Pikkit verified) |
| 2 | CFBPicker → SP+, JP+, The Power Rank | The only uniform public CFB model report card we have (Tableau, Andrew Percival). Use it to choose which CFB ratings to study. No CLV column; market baseline Line:MCS ATS 49.2%. | 2026 Wk 1–16, 500 games, copied 2026-11-25 from https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings — ATS leaders: JP+ 53.1%, SP+ 52.8%, University Foot-Ball 52.5%, Power Rank 52.5%. GRD leaders: Power Rank 54.45, Action Network 54.00, Sasser 53.73, JP+ 53.53. | third-party tracked (CFBPicker) |
| 3 | ClosingLine | 10k player-minutes Monte Carlo with an honest pre-tip replay: the market’s percentages were sharper than the sims. Teaches simulation design and scoring only on information known before tip. Use published *means* on NFL props, not QB rush p50s. | Site claim, copied in the 2026-11-22 audit: 2025–26 NBA sims 70% SU vs market favorite 69%. No multi-year ATS-vs-close ledger. | self-reported (SU, not CLV) |
| 4 | nflverse / nflfastR | Not a betting card — the substrate almost every serious NFL model sits on (EPA/play, WP, CPOE, schedules with historical closing lines). Learn leakage-safe features and how to grade vs the close. | Data/model platform; no ATS product. Repos actively pushed as of 2026-11-28 (nflfastR 559★, nflverse-data 452★). | n/a (data/model platform) |
| 5 | KenPom, Bart Torvik, EvanMiya | The CBB rating stack: tempo-free opponent-adjusted efficiency (KenPom/Torvik) and a player/lineup-driven alternative (EvanMiya). This is what to learn, even though no author ATS/CLV ledger was found. | No author-published ATS/CLV on kenpom.com, barttorvik.com, or evanmiya.com as of 2026-11-28. Do not invent one from third-party team ATS blogs. | not public (methods, not a betting ledger) |
| 6 | DARKO + Dunks & Threes EPM | The two public NBA building-block impact models: Kalman / per-stat decay (DARKO) and RAPM + box/SPM prior (EPM), plus EPM’s minutes model. Inputs, not betting cards. | EPM about page (audit 2026-11-22): minutes RMSE 4.6 vs 5.4 (14.5% better), 2023–24 to 2025–26 — projection error, not CLV. DARKO: no ATS/CLV ledger. | self-reported projection error / not public |
| 7 | MoneyPuck + Evolving-Hockey | Public NHL xG (GBM, AUC published, CSV dumps) and RAPM/GAR on-ice value. Learn shot-quality models and goaltending split-out. Betting CLV is not published. | MoneyPuck about page 2026-11-28: 2026–27 xG AUC 0.807 vs old 0.784, trained on >289k shots (2023–24 to 2025–26). No ATS/CLV. | self-reported (AUC, not betting) |
| 8 | Sam’s Models (lock-then-grade) | Best-in-class public hygiene: EPA-style ratings locked against the first line seen, then graded in public. NFL modestly above break-even on a still-small sample; NBA honestly below. Learn the process even when the record is noise. | https://samthemodelman.smmodel.workers.dev/nfl/record.html and /nba/record.html, copied 2026-11-28. NFL 73–58–5 (55.7%), 3+ edges 22–16 (57.9%). NBA 140–139–2 (50.2%), 3+ edges 45–53 (45.9%) — below 52.4% BE. Page itself says ‘still noise.’ The 2026-11-22 audit’s older NBA 104–99–2 is superseded. | self-reported (locked, not third-party verified) |

**Honorables.** Prediction Engine — public NBA 2026–27 hit-rate dashboard (37 graded days ending 2026-11-27): ML Elo ≥70% 76–19 (80.0%); points ≥65% 413–366 (53.0%); assists ≥65% 540–364 (59.7%). These are self-reported *hit rates*, not CLV, and rebounds are graded vs a model-set line. josh-silverman/nfl-ats-predictor — walk-forward 2019–2025 Elo+QB 64.3% SU vs market 66.5% (1,865 games); live 2026 66.7% vs market 71.4% at lock; log-loss favors the market. NBACapital v5 — Kalshi log-loss 0.540 vs market 0.531 on 29,172 liquid 2026–27 props (does not beat the market). David Sasser — CFBPicker ATS 52.1% / GRD 53.73 plus the best free 80% prop bands we use. Massey, ESPN FPI, inpredictable, 538 historical Elo/RAPTOR, PropSims CSV medians.

## Modeling approaches compared

Distinct families we actually encounter, and what each does well. A production betting model usually *combines* two or more (for example: EPA ratings + market regression + a minutes sim).

| Family | Typical inputs | What it does well | Weaknesses / watch-outs | Examples in this catalog |
| --- | --- | --- | --- | --- |
| **Elo / Bradley-Terry / logistic strength** | Game results, sometimes margin and QB/starting lineup; often a preseason prior | Simple, stable team ratings; easy to walk forward; good SU / win-probability baseline | Trails a sharp close unless you regress toward the market; slow to absorb injuries unless you add a QB term | nfelo, DRatings, Prediction Engine ML Elo, josh-silverman, 538 Elo, Sagarin |
| **Market-regressed / market-derived ratings** | Opens, closes, win totals, or implied team strength from the board | Best CLV hygiene; nfelo’s public ATS-vs-close is the demonstration | Easy to confuse ‘close to the close’ with an edge; FPI often *is* the market | nfelo, inpredictable, ESPN FPI as a prior |
| **Massey least squares / global linear ratings** | Score margins, home, opponent | Textbook linear-algebra rating; one system explains the whole season | Can be pulled by blowouts unless down-weighted; 2026 CFBPicker Massey ATS 48.9% | Massey, Sagarin points variants |
| **Tempo-free possession efficiency** | Points per possession, opponent adjustment, tempo, garbage-time filters | The right unit of analysis in basketball and CFB; best public CBB/CFB ratings live here | Team black boxes lag transfers and lineup shocks; no automatic prop layer | KenPom, Torvik, SP+, FEI |
| **Player- or lineup-driven team ratings** | RAPM / on-off, minutes, transfers, lineups | Updates faster when a star is out or a transfer lands; natural bridge to props | Noisier; needs a strong prior (box/SPM) and a minutes model | EvanMiya, EPM, DARKO, LEBRON, RAPTOR |
| **EPA on play-by-play** | nflfastR / cfbfastR PBP, situation, opponent | Best open football feature set (EPA/play, CPOE, success rate); natural opponent adjustment | Raw EPA is not a spread; must add injuries, weather, market anchors | nflfastR, Sam’s Models, nflscrapR-models (legacy) |
| **RAPM + box prior (plus-minus)** | On/off stints, box-score SPM prior, luck adjustment | Modern NBA (and hockey GAR) impact: isolates player value from teammates | Not a betting line by itself; needs minutes, opponent, and a conversion to points | EPM, LEBRON, Evolving-Hockey GAR |
| **Kalman / Bayesian per-stat decay** | Game-by-game box (and tracking) skill components | Principled updating and uncertainty; skill-component props (usage, rebound rate) | Official DARKO code is not on a public GitHub we found (APanalytics/DARKO 404) | DARKO |
| **Monte Carlo player-minutes sims** | Player ratings × projected minutes, injury report, last-year priors early | Joint props (correlations, TD, combo markets); honest pre-tip replay is possible | Garbage in (minutes / injury) = garbage out; p50 ≠ mean (ClosingLine QB rush lesson) | ClosingLine, PropSims, Dimers, nflseedR, SportsLine |
| **GBM / XGBoost (xG and props)** | Shots (location, angle, type) or box/rate features for props | State of the art for NHL shot quality (MoneyPuck AUC 0.807) and many prop means | Hit rate ≠ EV; must still convert a mean to a market probability and beat the close | MoneyPuck, Prediction Engine props, open xG repos |
| **Poisson / negative binomial counts** | Usage, rate, opponent defense, minutes | Natural model for goals, TDs, receptions, threes | Overdispersion and correlation across teammates need care | Often sitting under prop sims (ATD = 1−exp(−xTD) is the Poisson special case) |
| **In-game / live WP** | Score, time, timeouts, pregame spread | Decision quality (4th down) and live betting calibration | A great WP model can still have no sides CLV | nfl4th, inpredictable, Prediction Engine live checkpoints |
| **Cross-book +EV screens** | Many books’ prices, hold, limits | Line shopping and CLV *measurement* | **Not a model.** Excluded from the pipeline (OddsJam, PBA-style) | OddsJam, PBA-style (excluded) |

**Practical takeaway.** If the goal is *beating the close*, start with nflverse (features + historical closes) or CFBD (CFB lines), grade walk-forward against the close, and study nfelo’s published CLV ledger for the scorekeeping standard. If the goal is *building a better rating*, study KenPom/SP+ (possessions), EPM/DARKO (player impact), and MoneyPuck (xG). If the goal is *props*, start from minutes + usage + a distribution (ClosingLine / PropSims / Sasser bands), never from an aggregator EV screen.

## Entries by sport

Multi-sport sources appear under every sport they cover. Full write-ups are not repeated here — see **Full entries** below, once per source.

### NFL (45)

| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **ClosingLine** | A | y | none | sides, totals, props | 2025-26 NBA SU (pre-tip replay): 70% vs market favorite 69%; Calibration note: market percentages sharper | self-reported |
| **David Sasser** | A | y | none | sides, totals, props | CFB ATS 2026 Wk 1-16: 52.1%; CFB GRD: 53.73; CFB MAE: 11.78 | third-party tracked (CFB only; NFL/NBA not public) |
| **DraftKings / ESPN / public books (line sources)** | A | y | none | sides, totals, props | Market, not a model. | n/a (data/model platform) |
| **FiveThirtyEight sports models (historical)** | A | n | yes | sides, futures | Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat h | unverified |
| **josh-silverman NFL win-probability model** | A | n | yes | sides | 2019-2025 Elo+QB SU: 64.3%; 2019-2025 market SU: 66.5%; 2026 live SU vs market: 66.7% vs 71.4% | self-reported |
| **nfelo** | A | y | none | sides, totals | ATS vs close (header): 54.86%; ATS vs open (header): 56.93%; Avg CLV / play (header): 5.84%; Units since 2009 (header): +200.5; MAE: 10.1; 2026 ATS vs close: 54.4% (59 bets, +2.4u); 2026 ATS vs open: 56.9% (66 bets, +6.2u, CLV 3.64%) | self-reported |
| **nflreadr / nflreadpy** | A | n | yes |  | Client library, not a prediction model. | n/a (data/model platform) |
| **nflverse / nflfastR** | A | n | yes | sides, totals, props | Not a betting model; no ATS/CLV product. Model documentation is on Open Source Football / package docs. | n/a (data/model platform) |
| **nflverse-data** | A | n | yes |  | Data release, not a prediction model. | n/a (data/model platform) |
| **Sam the Model Man (Sam's Models)** | A | y | none | sides, totals | NFL ATS (first line seen): 73-58-5 (55.7%); NFL 3+ edge: 22-16 (57.9%); NBA ATS (first line seen): 140-139-2 (50.2%); NBA 3+ edge: 45-53 (45.9%) | self-reported |
| **The Odds API** | A | n | none | sides, totals, props | Market data, not a model. | n/a (data/model platform) |
| **The Power Rank (Ed Feng)** | A | n | none | sides, totals | CFB ATS: 52.5%; CFB GRD: 54.45; CFB MAE: 11.52 | third-party tracked (CFB only; NFL unverified) |
| **Action Network (model / power ratings)** | B | n | none | sides, totals | CFB GRD: 54.00 | third-party tracked (CFB model row) |
| **Armchair Logan** | B | y | none | sides, totals | Site/API notes a public record starting Week 8 2026. Exact ATS/CLV numbers were not recaptured on 2026-11-28 — treat as not public in this c | not public |
| **Dimers** | B | y | none | sides, totals, props | No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit. | not public |
| **DRatings (Jeff Donchess)** | B | y | none | sides, totals | CFB ATS 2026 Wk 1-16: 49.8% | third-party tracked (CFB only) |
| **ESPN FPI / BPI / football and basketball projections** | B | y | none | sides, totals, futures | CFB ATS 2026 Wk 1-16: 49.3% | third-party tracked (CFB only) |
| **inpredictable** | B | n | none | sides, totals | No ATS/CLV ledger copied in this pass. Unverified. | unverified |
| **Massey Ratings (Ken Massey)** | B | n | none | sides, totals | CFB ATS 2026 Wk 1-16: 48.9% | third-party tracked (CFB only) |
| **nfl4th** | B | n | yes | sides | Decision-quality model, not a sides ATS product. Record not applicable in the betting-CLV sense. | n/a (data/model platform) |
| **nflscrapR (legacy)** | B | n | yes |  | Research package, last push 2020-04-03. Not a betting product. | n/a (data/model platform) |
| **nflseedR** | B | n | yes | futures | Simulator library; no published ATS/CLV. | n/a (data/model platform) |
| **nflverse/nfldata** | B | n | yes |  | Data repo, not a prediction model. | n/a (data/model platform) |
| **Prediction Engine** | B | y | none | sides, totals, props | NBA ML Elo >=70%: 76-19 (80.0%); NBA Points >=65%: 413-366 (53.0%); NBA Assists >=65%: 540-364 (59.7%) | self-reported |
| **PropSims** | B | y | none | props | No public ATS/CLV/hit-rate ledger copied in this pass. Unverified. | not public |
| **Sagarin Ratings (Jeff Sagarin)** | B | n | none | sides, totals | Sagarin Golden ATS: 49.3%; Sagarin Predictor ATS: 48.7% | third-party tracked (CFB only) |
| **sebastianBP26 nfl_probability_engine** | B | n | yes | sides | No betting ATS/CLV ledger in this pass. n/a as a public record. | n/a (data/model platform) |
| **SportsLine** | B | n | none | sides, totals, props | CFB ATS: 52.2% | third-party tracked (CFB only) |
| **TeamRankings** | B | n | none | sides, totals | No single TeamRankings model ATS/CLV was copied from a results page on 2026-11-28. Do not treat site marketing as a record. CFBPicker did no | not public |
| **Alex Monahan** | C | n | none | sides, totals, props | No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record. | unverified |
| **Alpha Sports Insights / similar prop tools** | C | n | none | props | No ledger or stable methodology page copied. Unverified. | unverified |
| **DFS Kitchen** | C | n | none | props | No public ATS/CLV ledger copied in this pass. | not public |
| **FantasyPros (ECR / projections)** | C | y | none | props | Consensus rankings, not a betting ledger. | n/a (data/model platform) |
| **Football Gold** | C | y | none | sides, totals, props | No record copied; site blocked. | not public |
| **hedging_henry** | C | y | none | sides, totals | No public ledger copied in this pass. | not public |
| **Jake Venom** | C | y | none | sides, props | No citable ATS/CLV ledger copied on 2026-11-28. Not public in this catalog. | not public |
| **Matt Waldman / Footballguys (and Waldman sims)** | C | y | none | props, futures | No public ATS/CLV ledger. Unverified. | not public |
| **MySpariEdge** | C | y | none | props, sides | No public ledger copied in this pass. | not public |
| **OddsShark / Covers computer picks** | C | y | none | sides, totals | No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks. | unverified |
| **Props Made Easy** | C | n | none | props | No ATS/hit-rate/CLV ledger copied in this pass. Unverified. | not public |
| **RotoWire projections** | C | y | none | props | Not a betting ATS/CLV product. | n/a (data/model platform) |
| **The Handle Report** | C | y | none | sides, totals | Not a model record. | n/a (data/model platform) |
| **Warren Sharp / Sharp Football Analysis** | C | y | none | sides, totals, props | No public model ATS/CLV ledger copied in this pass. Paid product; treat claimed records as unverified unless locked on a third-party tracker | not public |
| **WhizardData** | C | y | none | props | No public ledger copied in this pass. | not public |
| **xEP (expected points / props handle)** | C | y | none | props | No public ledger copied in this pass. | not public |

### CFB (32)

| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **cfbfastR / CollegeFootballData** | A | n | yes | sides, totals | Data platform, not a single betting model. SP+ ratings hosted here are Bill Connelly's (see SP+ entry). | n/a (data/model platform) |
| **CFBPicker (Andrew Percival)** | A | n | none | sides | Line:MCS ATS (market): 49.2%; Top ATS (JP+): 53.1% | third-party tracked (tracker itself) |
| **David Sasser** | A | y | none | sides, totals, props | CFB ATS 2026 Wk 1-16: 52.1%; CFB GRD: 53.73; CFB MAE: 11.78 | third-party tracked (CFB only; NFL/NBA not public) |
| **DraftKings / ESPN / public books (line sources)** | A | y | none | sides, totals, props | Market, not a model. | n/a (data/model platform) |
| **FiveThirtyEight sports models (historical)** | A | n | yes | sides, futures | Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat h | unverified |
| **JP+** | A | n | none | sides, totals | CFB ATS: 53.1%; CFB GRD: 53.53 | third-party tracked |
| **SP+ (Bill Connelly)** | A | n | none | sides, totals | CFB ATS: 52.8%; CFB GRD: 53.26; CFB MAE: 11.63 | third-party tracked |
| **The Odds API** | A | n | none | sides, totals, props | Market data, not a model. | n/a (data/model platform) |
| **The Power Rank (Ed Feng)** | A | n | none | sides, totals | CFB ATS: 52.5%; CFB GRD: 54.45; CFB MAE: 11.52 | third-party tracked (CFB only; NFL unverified) |
| **Action Network (model / power ratings)** | B | n | none | sides, totals | CFB GRD: 54.00 | third-party tracked (CFB model row) |
| **Dimers** | B | y | none | sides, totals, props | No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit. | not public |
| **DRatings (Jeff Donchess)** | B | y | none | sides, totals | CFB ATS 2026 Wk 1-16: 49.8% | third-party tracked (CFB only) |
| **ESPN FPI / BPI / football and basketball projections** | B | y | none | sides, totals, futures | CFB ATS 2026 Wk 1-16: 49.3% | third-party tracked (CFB only) |
| **FEI / other Connelly-adjacent CFB ratings** | B | n | none | sides | No 2026 CFBPicker ATS figure was isolated for a standalone FEI row in the screenshots we have. Unverified in this catalog. | unverified |
| **Massey Ratings (Ken Massey)** | B | n | none | sides, totals | CFB ATS 2026 Wk 1-16: 48.9% | third-party tracked (CFB only) |
| **Sagarin Ratings (Jeff Sagarin)** | B | n | none | sides, totals | Sagarin Golden ATS: 49.3%; Sagarin Predictor ATS: 48.7% | third-party tracked (CFB only) |
| **SportsLine** | B | n | none | sides, totals, props | CFB ATS: 52.2% | third-party tracked (CFB only) |
| **TeamRankings** | B | n | none | sides, totals | No single TeamRankings model ATS/CLV was copied from a results page on 2026-11-28. Do not treat site marketing as a record. CFBPicker did no | not public |
| **University Foot-Ball** | B | n | none | sides | CFB ATS: 52.5% | third-party tracked |
| **Alex Monahan** | C | n | none | sides, totals, props | No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record. | unverified |
| **Beta_Rank** | C | n | none | sides | CFB ATS: 50.2% (495 results) | third-party tracked |
| **Blue Chip Analytics** | C | n | none | sides | CFB ATS: 50.2% | third-party tracked |
| **CFB Geek** | C | n | none | sides | CFB ATS: 51.2% | third-party tracked |
| **cfbpredictor / SatAnalytics / related BetBoltWatch CFB models** | C | n | none | sides | Individual ATS figures were not copied for these leftover handles on 2026-11-28. Check CFBPicker before citing a record. Unverified here. | unverified |
| **G3** | C | n | none | sides | CFB ATS: 50.8% | third-party tracked |
| **Jake Venom** | C | y | none | sides, props | No citable ATS/CLV ledger copied on 2026-11-28. Not public in this catalog. | not public |
| **McIllece Sports** | C | n | none | sides | CFB ATS: 49.8% | third-party tracked |
| **OddsShark / Covers computer picks** | C | y | none | sides, totals | No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks. | unverified |
| **PEARatings** | C | n | none | sides | CFB ATS: 47.7% | third-party tracked |
| **RotoWire projections** | C | y | none | props | Not a betting ATS/CLV product. | n/a (data/model platform) |
| **Ryder Analytics** | C | n | none | sides | CFB ATS: 50.2% | third-party tracked |
| **TShoeIndex** | C | n | none | sides | CFB ATS: 51.0% | third-party tracked |

### NBA (36)

| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **ClosingLine** | A | y | none | sides, totals, props | 2025-26 NBA SU (pre-tip replay): 70% vs market favorite 69%; Calibration note: market percentages sharper | self-reported |
| **DARKO (Andrew Patton et al.)** | A | n | none | sides, props, futures | No author-published ATS/CLV ledger found in this pass or the 2026-11-22 audit. Used widely as an input, not as a betting card. Record: not p | not public |
| **David Sasser** | A | y | none | sides, totals, props | CFB ATS 2026 Wk 1-16: 52.1%; CFB GRD: 53.73; CFB MAE: 11.78 | third-party tracked (CFB only; NFL/NBA not public) |
| **DraftKings / ESPN / public books (line sources)** | A | y | none | sides, totals, props | Market, not a model. | n/a (data/model platform) |
| **Dunks & Threes EPM** | A | n | none | sides, props, futures | Minutes RMSE: 4.6 (was 5.4) | self-reported (projection error only) |
| **FiveThirtyEight sports models (historical)** | A | n | yes | sides, futures | Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat h | unverified |
| **hoopR / sportsdataverse basketball** | A | n | yes |  | Data platform, not a prediction model. | n/a (data/model platform) |
| **nba_api (swar)** | A | n | yes |  | Client library, not a betting model. | n/a (data/model platform) |
| **Sam the Model Man (Sam's Models)** | A | y | none | sides, totals | NFL ATS (first line seen): 73-58-5 (55.7%); NFL 3+ edge: 22-16 (57.9%); NBA ATS (first line seen): 140-139-2 (50.2%); NBA 3+ edge: 45-53 (45.9%) | self-reported |
| **The Odds API** | A | n | none | sides, totals, props | Market data, not a model. | n/a (data/model platform) |
| **Action Network (model / power ratings)** | B | n | none | sides, totals | CFB GRD: 54.00 | third-party tracked (CFB model row) |
| **Dimers** | B | y | none | sides, totals, props | No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit. | not public |
| **DRatings (Jeff Donchess)** | B | y | none | sides, totals | CFB ATS 2026 Wk 1-16: 49.8% | third-party tracked (CFB only) |
| **ESPN FPI / BPI / football and basketball projections** | B | y | none | sides, totals, futures | CFB ATS 2026 Wk 1-16: 49.3% | third-party tracked (CFB only) |
| **inpredictable** | B | n | none | sides, totals | No ATS/CLV ledger copied in this pass. Unverified. | unverified |
| **LEBRON (BBall-Index / BBall-Index successors)** | B | n | none | sides, props, futures | No ATS/CLV ledger copied in this pass. Unverified as a betting record. | not public |
| **Massey Ratings (Ken Massey)** | B | n | none | sides, totals | CFB ATS 2026 Wk 1-16: 48.9% | third-party tracked (CFB only) |
| **NBACapital (internal)** | B | y | yes | props, sides | v5 log-loss: 0.540; Kalshi market log-loss: 0.531 | self-reported (vs Kalshi market) |
| **Prediction Engine** | B | y | none | sides, totals, props | NBA ML Elo >=70%: 76-19 (80.0%); NBA Points >=65%: 413-366 (53.0%); NBA Assists >=65%: 540-364 (59.7%) | self-reported |
| **PropSims** | B | y | none | props | No public ATS/CLV/hit-rate ledger copied in this pass. Unverified. | not public |
| **RAPTOR (FiveThirtyEight, historical)** | B | n | yes | sides, futures | Live 538 forecast track record was not re-audited from archives on 2026-11-28. Treat as unverified unless pulled from the data repo or web a | unverified |
| **Sagarin Ratings (Jeff Sagarin)** | B | n | none | sides, totals | Sagarin Golden ATS: 49.3%; Sagarin Predictor ATS: 48.7% | third-party tracked (CFB only) |
| **SportsLine** | B | n | none | sides, totals, props | CFB ATS: 52.2% | third-party tracked (CFB only) |
| **TeamRankings** | B | n | none | sides, totals | No single TeamRankings model ATS/CLV was copied from a results page on 2026-11-28. Do not treat site marketing as a record. CFBPicker did no | not public |
| **Alex Monahan** | C | n | none | sides, totals, props | No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record. | unverified |
| **Alpha Sports Insights / similar prop tools** | C | n | none | props | No ledger or stable methodology page copied. Unverified. | unverified |
| **DFS Kitchen** | C | n | none | props | No public ATS/CLV ledger copied in this pass. | not public |
| **FantasyPros (ECR / projections)** | C | y | none | props | Consensus rankings, not a betting ledger. | n/a (data/model platform) |
| **Jake Venom** | C | y | none | sides, props | No citable ATS/CLV ledger copied on 2026-11-28. Not public in this catalog. | not public |
| **MySpariEdge** | C | y | none | props, sides | No public ledger copied in this pass. | not public |
| **NBA model / props X handles (watch list)** | C | y | none | sides, props | No additional standalone NBA ATS/CLV ledgers were copied for leftover handles on 2026-11-28. See Sam / PE / ClosingLine / Sasser rows. | unverified |
| **OddsShark / Covers computer picks** | C | y | none | sides, totals | No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks. | unverified |
| **Props Made Easy** | C | n | none | props | No ATS/hit-rate/CLV ledger copied in this pass. Unverified. | not public |
| **RotoWire projections** | C | y | none | props | Not a betting ATS/CLV product. | n/a (data/model platform) |
| **WhizardData** | C | y | none | props | No public ledger copied in this pass. | not public |
| **xEP (expected points / props handle)** | C | y | none | props | No public ledger copied in this pass. | not public |

### CBB (21)

| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **Bart Torvik (T-Rank / barttorvik.com)** | A | n | none | sides, totals, futures | No author-published ATS/CLV ledger copied in this pass. Unverified as a betting record. | not public |
| **DraftKings / ESPN / public books (line sources)** | A | y | none | sides, totals, props | Market, not a model. | n/a (data/model platform) |
| **EvanMiya (Evan Miyakawa)** | A | n | none | sides, totals, futures | No author-published ATS/CLV ledger copied in this pass. Unverified as a betting record. | not public |
| **FiveThirtyEight sports models (historical)** | A | n | yes | sides, futures | Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat h | unverified |
| **hoopR / sportsdataverse basketball** | A | n | yes |  | Data platform, not a prediction model. | n/a (data/model platform) |
| **KenPom (Ken Pomeroy)** | A | n | none | sides, totals, futures | No author-published ATS, ROI, or CLV ledger found on kenpom.com in the 2026-11-28 pass. Third-party 'KenPom ATS' blog tables exist but were | not public |
| **The Odds API** | A | n | none | sides, totals, props | Market data, not a model. | n/a (data/model platform) |
| **Action Network (model / power ratings)** | B | n | none | sides, totals | CFB GRD: 54.00 | third-party tracked (CFB model row) |
| **Dimers** | B | y | none | sides, totals, props | No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit. | not public |
| **DRatings (Jeff Donchess)** | B | y | none | sides, totals | CFB ATS 2026 Wk 1-16: 49.8% | third-party tracked (CFB only) |
| **ESPN FPI / BPI / football and basketball projections** | B | y | none | sides, totals, futures | CFB ATS 2026 Wk 1-16: 49.3% | third-party tracked (CFB only) |
| **Massey Ratings (Ken Massey)** | B | n | none | sides, totals | CFB ATS 2026 Wk 1-16: 48.9% | third-party tracked (CFB only) |
| **ncaahoopR** | B | n | yes |  | Data package (232 stars, pushed 2026-02-08). Not a betting model. | n/a (data/model platform) |
| **Prediction Engine** | B | y | none | sides, totals, props | NBA ML Elo >=70%: 76-19 (80.0%); NBA Points >=65%: 413-366 (53.0%); NBA Assists >=65%: 540-364 (59.7%) | self-reported |
| **Sagarin Ratings (Jeff Sagarin)** | B | n | none | sides, totals | Sagarin Golden ATS: 49.3%; Sagarin Predictor ATS: 48.7% | third-party tracked (CFB only) |
| **SportsLine** | B | n | none | sides, totals, props | CFB ATS: 52.2% | third-party tracked (CFB only) |
| **TeamRankings** | B | n | none | sides, totals | No single TeamRankings model ATS/CLV was copied from a results page on 2026-11-28. Do not treat site marketing as a record. CFBPicker did no | not public |
| **Alex Monahan** | C | n | none | sides, totals, props | No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record. | unverified |
| **Haslametrics (John H. Wetzel / related)** | C | n | none | sides | No ATS/CLV ledger copied in this pass. Unverified. | unverified |
| **OddsShark / Covers computer picks** | C | y | none | sides, totals | No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks. | unverified |
| **RotoWire projections** | C | y | none | props | Not a betting ATS/CLV product. | n/a (data/model platform) |

### NHL (18)

| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| **DraftKings / ESPN / public books (line sources)** | A | y | none | sides, totals, props | Market, not a model. | n/a (data/model platform) |
| **Evolving-Hockey** | A | n | none | sides, props, futures | No betting ATS/CLV ledger copied in this pass. Unverified as a betting record. | not public |
| **fastRhockey / hockeyR** | A | n | yes |  | Data platform. hockeyR-models implements package xG; no betting CLV published. | n/a (data/model platform) |
| **FiveThirtyEight sports models (historical)** | A | n | yes | sides, futures | Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat h | unverified |
| **MoneyPuck** | A | n | none | sides, totals, props, futures | xG AUC 2026-27 model: 0.807 (was 0.784); Season AUCs: 0.810 / 0.811 / 0.801 | self-reported (model AUC, not betting) |
| **The Odds API** | A | n | none | sides, totals, props | Market data, not a model. | n/a (data/model platform) |
| **Action Network (model / power ratings)** | B | n | none | sides, totals | CFB GRD: 54.00 | third-party tracked (CFB model row) |
| **Dimers** | B | y | none | sides, totals, props | No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit. | not public |
| **DRatings (Jeff Donchess)** | B | y | none | sides, totals | CFB ATS 2026 Wk 1-16: 49.8% | third-party tracked (CFB only) |
| **hockeyR / expected-goals open models** | B | n | yes | sides | Research packages, not betting ledgers. | n/a (data/model platform) |
| **Massey Ratings (Ken Massey)** | B | n | none | sides, totals | CFB ATS 2026 Wk 1-16: 48.9% | third-party tracked (CFB only) |
| **Natural Stat Trick** | B | n | none |  | Data site, not a published betting model. | n/a (data/model platform) |
| **Prediction Engine** | B | y | none | sides, totals, props | NBA ML Elo >=70%: 76-19 (80.0%); NBA Points >=65%: 413-366 (53.0%); NBA Assists >=65%: 540-364 (59.7%) | self-reported |
| **SportsLine** | B | n | none | sides, totals, props | CFB ATS: 52.2% | third-party tracked (CFB only) |
| **Alex Monahan** | C | n | none | sides, totals, props | No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record. | unverified |
| **mcmacdonald/expected-goals-models** | C | n | yes | sides | Research repo, not a betting ledger. | n/a (data/model platform) |
| **OddsShark / Covers computer picks** | C | y | none | sides, totals | No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks. | unverified |
| **RotoWire projections** | C | y | none | props | Not a betting ATS/CLV product. | n/a (data/model platform) |

## Full entries

One write-up per source, ordered by priority tier then name. Aggregators are at the end.

#### Bart Torvik (T-Rank / barttorvik.com)

- **ID:** `torvik` · **Handles:** @barttorvik · **Priority:** A · **Category:** model
- **URL:** https://barttorvik.com/
- **GitHub:** none
- **Sports:** CBB · **Markets:** sides, totals, futures
- **Access:** free · **Output:** site table, CSV-ish exports
- **Already in our pipeline:** no · **Scrapeability:** works (HTML; barttorvik is commonly scraped by researchers)
- **Methodology:** KenPom-style tempo-free ratings with rich game-probability, resume, and 'what if' tooling. Widely used as the free KenPom alternative.
- **Unique edge / what to learn:** Best free public CBB efficiency board. Learn how a daily, open KenPom-style rating is presented and how game probs are derived from adjO/adjD/tempo.
- **Track record** (not public; seen 2026-11-28; source: https://barttorvik.com/): No author-published ATS/CLV ledger copied in this pass. Unverified as a betting record.

#### cfbfastR / CollegeFootballData

- **ID:** `cfbfastR` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://collegefootballdata.com/
- **GitHub:** https://github.com/sportsdataverse/cfbfastR
- **Sports:** CFB · **Markets:** sides, totals
- **Access:** freemium (CFBD API free key; rate limits) · **Output:** R package, REST API, CSV/parquet dumps
- **Already in our pipeline:** no · **Scrapeability:** works (API key at collegefootballdata.com/key)
- **Methodology:** Games, drives, PBP with EPA/PPA, team/player stats, recruiting, and a historical betting-lines endpoint. SP+ ratings also served via CFBD.
- **Unique edge / what to learn:** The nflverse analogue for CFB, including historical lines for CLV backtests. Python wrapper: CFBD/cfbd-python.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://collegefootballdata.com/): Data platform, not a single betting model. SP+ ratings hosted here are Bill Connelly's (see SP+ entry).

#### CFBPicker (Andrew Percival)

- **ID:** `cfbpicker` · **Handles:** @PDawg206 · **Priority:** A · **Category:** tracker
- **URL:** https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free · **Output:** Tableau dashboard
- **Already in our pipeline:** no · **Scrapeability:** works (Tableau public; we have screenshots, no automated fetcher)
- **Methodology:** Third-party tracker of ~60 public CFB prediction models, not itself a projection model. Metrics: GRD (grading), SUP/wSUP/pSUP, ATS/wATS/pATS, MAE, RSE, DAE. Lines from consensus (Line:MCS is the market baseline). Last published Nov 19, 2026. Dashboard copied as screenshots 2026-11-25 covering 2026 Wk 1-16, 500 games.
- **Unique edge / what to learn:** The only public, uniform, multi-model CFB report card we have. Use it to rank which CFB models deserve study; it is not a pick source. No CLV column.
- **Track record** (third-party tracked (tracker itself); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): Tracker, not a model. Line:MCS (market) ATS 49.2% on 500 games. ATS-sort leaders (copied 2026-11-25): JP+ 53.1%, SP+ 52.8%, University Foot-Ball 52.5%, Power Rank 52.5%, SportsLine 52.2%, David Sasser 52.1%. GRD-sort leaders: Power Rank 54.45, Action Network 54.00, Sasser 53.73, JP+ 53.53. Not a betting-CLV ledger.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### ClosingLine

- **ID:** `closingline` · **Handles:** @closinglineus · **Priority:** A · **Category:** model
- **URL:** https://closingline.us/
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** sides, totals, props
- **Access:** free · **Output:** site table, player page
- **Already in our pipeline:** yes · **Scrapeability:** works (closingline.us/nfl, /nba, /players)
- **Methodology:** Each game simulated 10,000 times from current player ratings x projected minutes with the injury report removed. Early season leans on last year. Data: ESPN via sportsdataverse; lines: DraftKings via ESPN. Player page publishes means, p50s, and TD expectations. (A separately named NHL app at closingline.app is not the same board.)
- **Unique edge / what to learn:** Honest pre-tip replay: on 2025-26 NBA they reported the market's probabilities were sharper than the sims. Learn player-minutes simulation and the discipline of scoring only with information known before tip. For NFL props, use published means (QB rush p50s can be unusable).
- **Track record** (self-reported; seen 2026-11-22; source: https://closingline.us/nba): On the NBA site, copied in our 2026-11-22 public-model audit: 'On every game of 2025-26, replayed with only what was known before tip-off, the sims picked the winner 70% of the time; the betting favorite, 69%. The market's percentages were sharper.' Self-reported. No multi-year ATS-vs-close ledger found. NFL record not separately published.
- **Sample size:** Every 2025-26 NBA game (site claim)

#### DARKO (Andrew Patton et al.)

- **ID:** `darko` · **Handles:** @apstats · **Priority:** A · **Category:** model
- **URL:** https://apanalytics.shinyapps.io/DARKO/
- **GitHub:** none
- **Sports:** NBA · **Markets:** sides, props, futures
- **Access:** free · **Output:** Shiny app, CSV exports (when posted)
- **Already in our pipeline:** no · **Scrapeability:** works (Shiny; CSVs when linked)
- **Methodology:** Kalman-filter / per-stat decay rating that updates box and (historically) tracking-informed skill after every game. Separates skill components (scoring, playmaking, rebounding, defense) rather than a single plus-minus.
- **Unique edge / what to learn:** The other public NBA building-block rating (alongside EPM/LEBRON). Learn Bayesian updating / Kalman decay and skill-component design. Official GitHub APanalytics/DARKO 404 as of 2026-11-28.
- **Track record** (not public; seen 2026-11-28; source: https://apanalytics.shinyapps.io/DARKO/): No author-published ATS/CLV ledger found in this pass or the 2026-11-22 audit. Used widely as an input, not as a betting card. Record: not public.

#### David Sasser

- **ID:** `sasser` · **Handles:** @davidsasser · **Priority:** A · **Category:** model
- **URL:** https://davidsasser.com/nfl
- **GitHub:** none
- **Sports:** NFL, NBA, CFB · **Markets:** sides, totals, props
- **Access:** free · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (davidsasser.com/nfl and /nfl/props, /nba)
- **Methodology:** No public methodology page (/about and /methodology 404 as of 2026-11-22). Board shows projected scores, win probability, model spread/total, 80% prediction ranges on props, and a model-edge ATS pick. Prop history includes hit counts vs the current line.
- **Unique edge / what to learn:** Best free prop intervals we use (80% bands produce a usable SD). Game board is easy to consensus. Learn the habit of publishing uncertainty, not just a point.
- **Track record** (third-party tracked (CFB only; NFL/NBA not public); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): Sasser's own site does not publish a long-run ATS/CLV ledger. Independently, CFBPicker (Andrew Percival Tableau) through 2026 Wk 1-16, 500 FBS games: David Sasser ATS 52.1%, wATS 53.1%, pATS 53.2%, GRD 53.73 (3rd on the GRD sort, 6th on the ATS sort), MAE 11.78. Third-party tracked, not a betting-tracker verification. NFL/NBA records: not public on the site.
- **Sample size:** CFB 500 games, 2026 Wk 1-16

#### DraftKings / ESPN / public books (line sources)

- **ID:** `odds-api-io-etc` · **Handles:** — · **Priority:** A · **Category:** market_data
- **URL:** https://sportsbook.draftkings.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** free (public board) · **Output:** site, internal APIs
- **Already in our pipeline:** yes · **Scrapeability:** works (DK board fetcher in nfl-models; other books vary)
- **Methodology:** Sportsbook prices. We already pull DK NFL boards in nfl-models (rotowire_dk / DK endpoints). Lines are the target, not a model.
- **Unique edge / what to learn:** The comparison price for every model pick.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://sportsbook.draftkings.com/): Market, not a model.

#### Dunks & Threes EPM

- **ID:** `dunks-epm` · **Handles:** @nbadunksandthrees · **Priority:** A · **Category:** model
- **URL:** https://dunksandthrees.com/
- **GitHub:** none
- **Sports:** NBA · **Markets:** sides, props, futures
- **Access:** freemium · **Output:** site table
- **Already in our pipeline:** no · **Scrapeability:** partial (public tables; some exports may be gated)
- **Methodology:** EPM (Estimated Plus-Minus): RAPM-style plus-minus regularized with a box-score prior (SPM). Minutes model published with RMSE. Used as a building block for team ratings and player projections.
- **Unique edge / what to learn:** The current public workhorse NBA impact metric. Learn RAPM + box prior, and why a minutes model (RMSE) matters as much as the plus-minus itself. Projection error is not betting CLV.
- **Track record** (self-reported (projection error only); seen 2026-11-22; source: https://dunksandthrees.com/): About-page minutes RMSE, copied in the 2026-11-22 NBACapital audit: minutes RMSE 4.6 vs 5.4 previously (14.5% better) over 2023-24 to 2025-26. That is projection error, not ATS/CLV. No betting ledger found.
- **Sample size:** 2023-24 to 2025-26 minutes model

#### EvanMiya (Evan Miyakawa)

- **ID:** `evanmiya` · **Handles:** @EvanMiya · **Priority:** A · **Category:** model
- **URL:** https://evanmiya.com/
- **GitHub:** none
- **Sports:** CBB · **Markets:** sides, totals, futures
- **Access:** freemium / paid tiers · **Output:** site table
- **Already in our pipeline:** no · **Scrapeability:** partial / possible paywall on some tables
- **Methodology:** Player-driven CBB ratings (roster-level RAPM / lineup style contributions) rather than team-only tempo-free. Transfers and lineup changes feed the rating faster than a team black box.
- **Unique edge / what to learn:** The leading player-based public CBB rating. Learn how to bring transfers and minutes into a team projection mid-season.
- **Track record** (not public; seen 2026-11-28; source: https://evanmiya.com/): No author-published ATS/CLV ledger copied in this pass. Unverified as a betting record.

#### Evolving-Hockey

- **ID:** `evolving-hockey` · **Handles:** @EvolvingHockey · **Priority:** A · **Category:** model
- **URL:** https://evolving-hockey.com/
- **GitHub:** none
- **Sports:** NHL · **Markets:** sides, props, futures
- **Access:** freemium / paid tools · **Output:** site
- **Already in our pipeline:** no · **Scrapeability:** partial / possible paywall on some tools
- **Methodology:** Public RAPM / GAR (goals above replacement) and expected-goals family for skaters and goalies. Regularized on/off plus shot-quality models.
- **Unique edge / what to learn:** The RAPM analogue in hockey. Learn GAR / WAR-style value and how on-ice regularized models work with linemates.
- **Track record** (not public; seen 2026-11-28; source: https://evolving-hockey.com/): No betting ATS/CLV ledger copied in this pass. Unverified as a betting record.

#### fastRhockey / hockeyR

- **ID:** `fastrhockey` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://fastrhockey.sportsdataverse.org/
- **GitHub:** https://github.com/sportsdataverse/fastRhockey
- **Sports:** NHL · **Markets:** —
- **Access:** free · **Output:** R package
- **Already in our pipeline:** no · **Scrapeability:** works (package)
- **Methodology:** Tidy hockey PBP and box data (NHL and other leagues). Related: danmorse314/hockeyR (xG models in hockeyR-models).
- **Unique edge / what to learn:** Open NHL event data for rolling your own xG or win models.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/sportsdataverse/fastRhockey): Data platform. hockeyR-models implements package xG; no betting CLV published.

#### FiveThirtyEight sports models (historical)

- **ID:** `fivethirtyeight-data` · **Handles:** @538 · **Priority:** A · **Category:** data_platform
- **URL:** https://github.com/fivethirtyeight/data
- **GitHub:** https://github.com/fivethirtyeight/data
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, futures
- **Access:** free (data only; 538 site closed) · **Output:** CSV in GitHub
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub data; original article URLs often redirect)
- **Methodology:** Classic Elo (NFL/NBA/soccer), RAPTOR (NBA box + on/off blend), CARMELO-style career curves. Site is defunct; data repo remains. NFL Elo and NBA RAPTOR CSVs are the usable artifacts.
- **Unique edge / what to learn:** The reference public Elo/RAPTOR implementations. Use as a historical benchmark, not a live board.
- **Track record** (unverified; seen 2026-11-28; source: https://github.com/fivethirtyeight/data): Original forecast track records were published on FiveThirtyEight; the live site now redirects and was not re-audited on 2026-11-28. Treat historical accuracy claims as unverified unless pulled from archived pages or the data repo readme.

#### hoopR / sportsdataverse basketball

- **ID:** `hoopr` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://hoopr.sportsdataverse.org/
- **GitHub:** https://github.com/sportsdataverse/hoopR
- **Sports:** NBA, CBB · **Markets:** —
- **Access:** free · **Output:** R package, bulk PBP dumps
- **Already in our pipeline:** no · **Scrapeability:** works (package); nba_api itself is often blocked from cloud IPs
- **Methodology:** ESPN/NBA play-by-play and box dumps; companion to nba_api and ncaahoopR (lbenz730).
- **Unique edge / what to learn:** Bulk NBA/NCAAB PBP without living on stats.nba.com rate limits.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/sportsdataverse/hoopR): Data platform, not a prediction model.

#### josh-silverman NFL win-probability model

- **ID:** `josh-silverman-nfl` · **Handles:** — · **Priority:** A · **Category:** model
- **URL:** https://josh-silverman.github.io/nfl-ats-predictor/
- **GitHub:** https://github.com/josh-silverman/nfl-ats-predictor
- **Sports:** NFL · **Markets:** sides
- **Access:** free · **Output:** GitHub, GitHub Pages ledger
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub + Pages)
- **Methodology:** Leakage-safe Elo + starting-QB adjustment, walk-forward 2019-2025, pre-registered criteria, live 2026 ledger locked before kickoff. pandas/scikit-learn. Explicitly reports trailing the betting market.
- **Unique edge / what to learn:** A rare open repo that pre-registers success, locks a live ledger, and publishes the result that public team stats did not beat the spread. Learn how to be honest about the market gap (log loss, calibration).
- **Track record** (self-reported; seen 2026-11-28; source: https://github.com/josh-silverman/nfl-ats-predictor): Copied from the repo README (live ledger auto-updated Nov 24, 2026): walk-forward 2019-2025, 1,865 games, Elo+QB 64.3% SU [62.1, 66.4], log loss 0.635 vs market 66.5% SU / 0.608 log loss. Live 2026 (84 decided games, Weeks 6-11): headline pick 66.7% winners vs market 71.4% at lock; log loss vs market +0.0191 (positive = market better). Self-reported in-repo, walk-forward, not a betting-service claim.
- **Sample size:** 1,865 games 2019-2025; 84 live 2026 games through Week 11

#### JP+

- **ID:** `jp-plus` · **Handles:** @JPPlusCFB · **Priority:** A · **Category:** model
- **URL:** https://x.com/JPPlusCFB
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides, totals
- **Access:** free (X / public ratings; also on CFBPicker) · **Output:** tweet, tracker
- **Already in our pipeline:** no · **Scrapeability:** X / Tableau only (no dedicated site confirmed)
- **Methodology:** Public CFB predictive rating tracked on CFBPicker. Full methodology not independently documented in this pass.
- **Unique edge / what to learn:** Led the 2026 CFBPicker ATS sort (53.1%) on 500 games. Highest priority CFB model to study if a methods writeup can be found.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: JP+ ATS 53.1% (1st on ATS sort), wATS 53.7%, pATS 52.2%, GRD 53.53 (4th on GRD sort), MAE 11.61. Third-party tracked. No CLV.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### KenPom (Ken Pomeroy)

- **ID:** `kenpom` · **Handles:** @KenPom · **Priority:** A · **Category:** model
- **URL:** https://kenpom.com/
- **GitHub:** none
- **Sports:** CBB · **Markets:** sides, totals, futures
- **Access:** freemium (subscriber tables; some free) · **Output:** site table
- **Already in our pipeline:** no · **Scrapeability:** paywall (subscriber tables); some rankings are public
- **Methodology:** Tempo-free, opponent-adjusted offensive/defensive efficiency (points per possession), tempo, luck, and game-level pythagorean win probabilities. The template for modern CBB ratings.
- **Unique edge / what to learn:** The CBB rating almost everyone else is judged against. Learn possessions as the unit of analysis, opponent adjustment, and tempo. No author-published ATS/CLV ledger was found on 2026-11-28 — do not invent one from third-party team ATS tables.
- **Track record** (not public; seen 2026-11-28; source: https://kenpom.com/): No author-published ATS, ROI, or CLV ledger found on kenpom.com in the 2026-11-28 pass. Third-party 'KenPom ATS' blog tables exist but were not independently audited and are not copied here. Record: not public.

#### MoneyPuck

- **ID:** `moneypuck` · **Handles:** @MoneyPuck · **Priority:** A · **Category:** model
- **URL:** https://moneypuck.com/
- **GitHub:** none
- **Sports:** NHL · **Markets:** sides, totals, props, futures
- **Access:** free · **Output:** site table, CSV downloads
- **Already in our pipeline:** no · **Scrapeability:** works (site + CSV)
- **Methodology:** Gradient-boosted expected-goals (shot-quality) models plus a pre-game win model rebuilt January 2025 (ability-to-win, scoring chances, goaltending ~29% of the model). New 2026-27 xG trained on >289k shots from 2023-24 to 2025-26. No official MoneyPuck GitHub found.
- **Unique edge / what to learn:** The public NHL xG standard. Learn shot-based xG (GBM), goaltending split-out, and publishing AUC rather than a betting ATS. CSV dumps make research easy.
- **Track record** (self-reported (model AUC, not betting); seen 2026-11-28; source: https://moneypuck.com/about.htm): About page, copied 2026-11-28: new 2026-27 xG AUC 0.807 vs old 0.784 overall; season AUCs 0.810 / 0.811 / 0.801. This is shot-classification quality, not ATS or CLV. No betting ledger found.
- **Sample size:** >289k shots, 2023-24 to 2025-26

#### nba_api (swar)

- **ID:** `nba-api` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://github.com/swar/nba_api
- **GitHub:** https://github.com/swar/nba_api
- **Sports:** NBA · **Markets:** —
- **Access:** free · **Output:** Python package
- **Already in our pipeline:** no · **Scrapeability:** works locally; often blocked from cloud IPs
- **Methodology:** Community Python client for stats.nba.com and related NBA endpoints (box, PBP, tracking when available). Data client, not a prediction model.
- **Unique edge / what to learn:** The usual Python path onto official NBA stats. Cloud IPs are often blocked; pair with hoopR dumps.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/swar/nba_api): Client library, not a betting model.

#### nfelo

- **ID:** `nfelo` · **Handles:** — · **Priority:** A · **Category:** model
- **URL:** https://www.nfeloapp.com/
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals
- **Access:** free (site; betting card may be gated) · **Output:** site table, performance dashboard
- **Already in our pipeline:** yes · **Scrapeability:** partial (HTML performance page works; weekly game board has failed our nfl-models parse before)
- **Methodology:** Elo-style team ratings with QB, market-informed preseason priors (win totals), and explicit market regression toward the close. Public performance page reports ATS vs open and vs close, units, MAE, and average CLV per play, season by season from 2009.
- **Unique edge / what to learn:** The most complete public NFL CLV/ATS-vs-close ledger we found. Learn: preseason market anchors, regressing toward the close, and treating CLV — not short-sample ATS — as the lead diagnostic.
- **Track record** (self-reported; seen 2026-11-28; source: https://www.nfeloapp.com/games/nfl-model-performance/): Self-published performance page, copied 2026-11-28. Headline: 66.79% SU accuracy; ATS vs opening line 56.93%; ATS vs closing line 54.86%; +200.5 units since 2009 (open-bet series in the header); mean CLV 5.84% per play; MAE 10.1 (essentially tied with the close, +0.01 vs close MAE). 2026 season-to-date in the table: 66 open bets 56.9% ATS +6.2u, CLV 3.64%; 59 close bets 54.4% ATS +2.4u. 2025 close ATS 52.4% (+0.1u) on 103 bets. 2024 was a down year (close ATS 48.1%, -9.6u). Not Action Network / BetStamp / Pikkit verified.
- **Sample size:** Season table 2009-2026; 2026 close n=59 as of the 2026-11-28 page

#### nflreadr / nflreadpy

- **ID:** `nflreadr` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://nflreadr.nflverse.com
- **GitHub:** https://github.com/nflverse/nflreadr
- **Sports:** NFL · **Markets:** —
- **Access:** free · **Output:** R package, Python package
- **Already in our pipeline:** no · **Scrapeability:** works
- **Methodology:** Thin clients over nflverse-data releases (load_pbp, load_schedules, load_player_stats, etc.).
- **Unique edge / what to learn:** The recommended way to consume nflverse without scraping.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nflreadr): Client library, not a prediction model.

#### nflverse / nflfastR

- **ID:** `nflverse-nflfastR` · **Handles:** @nflfastR · **Priority:** A · **Category:** data_platform
- **URL:** https://www.nflfastr.com/
- **GitHub:** https://github.com/nflverse/nflfastR
- **Sports:** NFL · **Markets:** sides, totals, props
- **Access:** free · **Output:** R package, parquet/CSV releases, docs
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub releases / nflreadr / nflreadpy; no key)
- **Methodology:** Play-by-play scrape plus in-package Expected Points, Win Probability (with/without pregame spread), Completion Probability, and expected YAC models. Releases via nflverse-data (PBP 1999–present, schedules with closing spread/total/ML, rosters, NGS, injuries).
- **Unique edge / what to learn:** The public substrate almost every serious NFL model sits on. Learn EPA/play, CPOE, leakage-safe as-of-kickoff features, and how a WP model is built. Not itself a sides-betting product.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nflfastR): Not a betting model; no ATS/CLV product. Model documentation is on Open Source Football / package docs.

#### nflverse-data

- **ID:** `nflverse-data` · **Handles:** — · **Priority:** A · **Category:** data_platform
- **URL:** https://github.com/nflverse/nflverse-data/releases
- **GitHub:** https://github.com/nflverse/nflverse-data
- **Sports:** NFL · **Markets:** —
- **Access:** free · **Output:** parquet, CSV, RDS
- **Already in our pipeline:** no · **Scrapeability:** works (curl GitHub releases)
- **Methodology:** Nightly-ish automated dumps of nflfastR/nflverse tables, including historical closing lines on the schedules release.
- **Unique edge / what to learn:** Best free source of NFL closing spreads/totals for walk-forward CLV tests.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nflverse-data/releases): Data release, not a prediction model.

#### Sam the Model Man (Sam's Models)

- **ID:** `sam-the-model-man` · **Handles:** @TheModelManSam, @sammodelmanhoop · **Priority:** A · **Category:** model
- **URL:** https://samthemodelman.smmodel.workers.dev/index.html
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** sides, totals
- **Access:** free · **Output:** site table, public record pages
- **Already in our pipeline:** yes · **Scrapeability:** works (workers.dev boards + /nfl/record.html + /nba/record.html)
- **Methodology:** EPA-style play-by-play team ratings, opponent-adjusted, projected scores locked against the first line the model saw (never re-priced). Graded in public after the game. Site states every number is model output, not hand-entered.
- **Unique edge / what to learn:** Best-in-class lock-then-grade hygiene among free sites. The NBA record is honestly below break-even; the NFL record is modestly above on a still-small sample. Learn the process even when the record is noise.
- **Track record** (self-reported; seen 2026-11-28; source: https://samthemodelman.smmodel.workers.dev/nfl/record.html): Copied from the public record pages on 2026-11-28. NFL: 73-58-5 (55.7%), 22-16 (57.9%) on 3+ edges, 3-2 on 6+ edges, graded vs first-seen line; page itself says break-even at -110 is 52.4% and 'every line here is still noise.' NBA: 140-139-2 (50.2%), 45-53 (45.9%) on 3+ edges, 10-12 on 6+ — below break-even. Self-reported, locked, not third-party verified.
- **Sample size:** NFL 73-58-5 through 2026-11-27 slates; NBA 140-139-2 through 2026-11-27
- **Notes:** On the trusted X list. Also listed on BetBoltWatch. NBA hoop account: @sammodelmanhoop.

#### SP+ (Bill Connelly)

- **ID:** `sp-plus` · **Handles:** @ESPN_BillC, @bcfremeau · **Priority:** A · **Category:** model
- **URL:** https://collegefootballdata.com/
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides, totals
- **Access:** free (ratings via CFBD / ESPN; commentary often paid) · **Output:** site tables, API
- **Already in our pipeline:** no · **Scrapeability:** works (CFBD API; also ESPN writeups)
- **Methodology:** Tempo-free, opponent-adjusted offensive/defensive/special-teams efficiency plus garbage-time down-weighting. Successor to S&P+ / FEI-adjacent tradition. Ratings republished on CFBD.
- **Unique edge / what to learn:** The best-known public CFB efficiency rating. CFBPicker 2026: 2nd in ATS (52.8%). Learn possession-level opponent adjustment rather than raw yards.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: SP+ ATS 52.8%, wATS 53.1%, pATS 52.2%, GRD 53.26, MAE 11.63. Third-party tracked. No author-published CLV ledger found.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### The Odds API

- **ID:** `the-odds-api` · **Handles:** — · **Priority:** A · **Category:** market_data
- **URL:** https://the-odds-api.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** freemium (API key, rate limits) · **Output:** API
- **Already in our pipeline:** no · **Scrapeability:** works (API key)
- **Methodology:** Multi-book odds snapshot API (spreads, totals, moneylines, some props). Not a prediction model. Needed for CLV and market-implied probabilities.
- **Unique edge / what to learn:** The practical way to store opens/closes for a walk-forward CLV test.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://the-odds-api.com/): Market data, not a model.

#### The Power Rank (Ed Feng)

- **ID:** `the-power-rank` · **Handles:** @thepowerrank · **Priority:** A · **Category:** model
- **URL:** https://thepowerrank.com/
- **GitHub:** none
- **Sports:** NFL, CFB · **Markets:** sides, totals
- **Access:** freemium / paid newsletters · **Output:** site, daily videos, newsletter
- **Already in our pipeline:** no · **Scrapeability:** unknown (not in our NFL pipeline)
- **Methodology:** Predictive analytics / power ratings (Stanford PhD founder). Public CFB projections are tracked on CFBPicker.
- **Unique edge / what to learn:** On the 2026 CFBPicker board (500 games, Wk 1-16) Power Rank ranked 1st on GRD (54.45) and 4th on ATS (52.5%, wATS 54.5%). Strong candidate to study for CFB rating design — full methodology is not fully public.
- **Track record** (third-party tracked (CFB only; NFL unverified); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: ATS 52.5%, wATS 54.5%, pATS 51.9%, GRD 54.45 (best on the GRD screenshot), MAE 11.52 (best or near-best). Third-party tracked. NFL ATS/CLV not copied from thepowerrank.com in this pass (unverified).
- **Sample size:** CFB 500 games, 2026 Wk 1-16

#### Action Network (model / power ratings)

- **ID:** `action-network-models` · **Handles:** @ActionNetworkHQ · **Priority:** B · **Category:** model
- **URL:** https://www.actionnetwork.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals
- **Access:** freemium · **Output:** site, app
- **Already in our pipeline:** no · **Scrapeability:** partial / paywall
- **Methodology:** Action publishes power ratings and expert/computer content, plus a third-party pick-tracking product. The CFBPicker 'Action Network' row is a projection model tracked by Percival, distinct from Action's tout-tracking product.
- **Unique edge / what to learn:** CFBPicker 2026 GRD 54.00 (2nd). Also the best-known third-party pick verifier (use it to verify others; do not confuse the two).
- **Track record** (third-party tracked (CFB model row); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: Action Network GRD 54.00 (2nd on GRD sort). Exact ATS % was not on the ATS-sort crop we have; do not invent it. No CLV copied from Action itself.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### Armchair Logan

- **ID:** `armchair-logan` · **Handles:** @ArmChairLogan · **Priority:** B · **Category:** model
- **URL:** https://football.armchairlogan.workers.dev/
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals
- **Access:** free · **Output:** API, site board
- **Already in our pipeline:** yes · **Scrapeability:** works (API /api/state?check=<epoch-ms>)
- **Methodology:** GET /api/state returns games[].consensus (away/home score, margin, total, winner, pick vs provisional). Operator describes +/-0.1 score offsets as cosmetic. No player-level props in the state payload (confirmed 2026-11-26).
- **Unique edge / what to learn:** Clean JSON consensus board. Learn a simple published-state API pattern. Public record starts Week 8 per the operator; figures were not recaptured on 2026-11-28.
- **Track record** (not public; seen 2026-11-28; source: https://football.armchairlogan.workers.dev/): Site/API notes a public record starting Week 8 2026. Exact ATS/CLV numbers were not recaptured on 2026-11-28 — treat as not public in this catalog until re-copied from the board.

#### Dimers

- **ID:** `dimers` · **Handles:** — · **Priority:** B · **Category:** model
- **URL:** https://www.dimers.com/bet-hub/nfl/schedule
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** freemium · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (schedule HTML; can be brittle)
- **Methodology:** Widely described as large Monte Carlo sim boards (commonly 10,000 sims). No methodology page was verified (404 as of 2026-11-22).
- **Unique edge / what to learn:** Convenient fair-line board. In our NFL workflow late numbers sometimes just track the market — say so when they do.
- **Track record** (not public; seen 2026-11-28; source: https://www.dimers.com/nba/predictions): No ATS/CLV ledger verified on a Dimers page in this pass or the 2026-11-22 audit.

#### DRatings (Jeff Donchess)

- **ID:** `dratings` · **Handles:** @DRatings · **Priority:** B · **Category:** model
- **URL:** https://www.dratings.com/predictor/nfl-football-predictions/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals
- **Access:** free · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (predictor pages)
- **Methodology:** Documented as logistic / Bradley-Terry, games weighted, with sport-specific injury adjustments (methodology page).
- **Unique edge / what to learn:** Simple, stable, multi-sport team-strength prior. In our NFL workflow it often inflates favorites — down-weight when stale at QB. Not a player-prop model.
- **Track record** (third-party tracked (CFB only); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): No long-run CLV ledger found on the methodology page (2026-11-22). CFBPicker 2026 Wk 1-16, 500 games: DRatings ATS 49.8%, wATS 48.5%, pATS 47.3%, GRD 52.08, MAE 12.05 — below the -110 break-even and below Line:MCS on that board.
- **Sample size:** CFB 500 games, 2026 Wk 1-16

#### ESPN FPI / BPI / football and basketball projections

- **ID:** `espn-fpi-bpi` · **Handles:** @espn · **Priority:** B · **Category:** model
- **URL:** https://www.espn.com/nfl/fpi
- **GitHub:** none
- **Sports:** NFL, NBA, CFB, CBB · **Markets:** sides, totals, futures
- **Access:** free · **Output:** site, API (scoreboard/summary, fantasy projections)
- **Already in our pipeline:** yes · **Scrapeability:** works (site API + fantasy projection API with X-Fantasy-Filter)
- **Methodology:** Football Power Index / Basketball Power Index: expected margin vs an average opponent, opponent/pace/home/travel/rest, preseason expectations, player-based availability, season sims. NFL weekly player projections (Mike Clay shop / FFL API) are a separate product we already ingest.
- **Unique edge / what to learn:** The default market-quality public power rating. FPI is often close to the close — useful as a prior, easy to overfit if you treat it as an edge. CFBPicker 2026: ESPN FPI ATS 49.3% (29th of 29 on the ATS screenshot).
- **Track record** (third-party tracked (CFB only); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): ESPN does not publish a betting ATS/CLV ledger. CFBPicker 2026 Wk 1-16, 500 games: ESPN FPI ATS 49.3%, wATS 45.4%, pATS 47.3%, GRD 51.12, MAE 11.94.
- **Sample size:** CFB 500 games, 2026 Wk 1-16

#### FEI / other Connelly-adjacent CFB ratings

- **ID:** `fei-billc` · **Handles:** @bcfremeau · **Priority:** B · **Category:** model
- **URL:** https://www.bcfremeau.com/
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free / commentary · **Output:** site
- **Already in our pipeline:** no · **Scrapeability:** unknown
- **Methodology:** FEI (Brian Fremeau) is a drive-efficiency / opponent-adjusted CFB rating in the same family as SP+. Confirm current publication venue before scraping.
- **Unique edge / what to learn:** Drive-efficiency alternative to SP+ possession ratings.
- **Track record** (unverified; seen 2026-11-28; source: https://www.bcfremeau.com/): No 2026 CFBPicker ATS figure was isolated for a standalone FEI row in the screenshots we have. Unverified in this catalog.

#### hockeyR / expected-goals open models

- **ID:** `hockeyr-models` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://github.com/danmorse314/hockeyR
- **GitHub:** https://github.com/danmorse314/hockeyR
- **Sports:** NHL · **Markets:** sides
- **Access:** free · **Output:** R package, GitHub
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub)
- **Methodology:** hockeyR packages NHL data; related repos (e.g. mcmacdonald/expected-goals-models) implement open xG. danmorse314/hockeyR pushed 2024-03-15 (54 stars).
- **Unique edge / what to learn:** Open xG you can retrain. Complement to MoneyPuck (closed code, public CSVs).
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/danmorse314/hockeyR): Research packages, not betting ledgers.

#### inpredictable

- **ID:** `inpredictable` · **Handles:** — · **Priority:** B · **Category:** model
- **URL:** https://www.inpredictable.com/
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** sides, totals
- **Access:** free · **Output:** site tables, WP charts
- **Already in our pipeline:** no · **Scrapeability:** unknown
- **Methodology:** In-game win probability and market-implied team ratings (stats.inpredictable.com). Often used as a market-derived prior rather than a pure fundamentals model.
- **Unique edge / what to learn:** Learn how to back out team strength from the market and how live WP is calibrated.
- **Track record** (unverified; seen 2026-11-28; source: https://www.inpredictable.com/): No ATS/CLV ledger copied in this pass. Unverified.

#### LEBRON (BBall-Index / BBall-Index successors)

- **ID:** `lebron-bballindex` · **Handles:** @bball_index · **Priority:** B · **Category:** model
- **URL:** https://www.bball-index.com/
- **GitHub:** none
- **Sports:** NBA · **Markets:** sides, props, futures
- **Access:** freemium / paid · **Output:** site
- **Already in our pipeline:** no · **Scrapeability:** partial / paywall
- **Methodology:** LEBRON (Luck-adjusted player Estimate using Box prior Regularized ON-off) — RAPM family with a box prior, similar spirit to EPM. Tracking-augmented skill components on the product site.
- **Unique edge / what to learn:** Another RAPM+prior implementation to compare with EPM. Learn luck-adjustment and on/off regularization.
- **Track record** (not public; seen 2026-11-28; source: https://www.bball-index.com/): No ATS/CLV ledger copied in this pass. Unverified as a betting record.

#### Massey Ratings (Ken Massey)

- **ID:** `massey` · **Handles:** @masseyratings · **Priority:** B · **Category:** model
- **URL:** https://masseyratings.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals
- **Access:** free · **Output:** site tables
- **Already in our pipeline:** no · **Scrapeability:** works (HTML grids; nfl-nov19 had a parse)
- **Methodology:** Least-squares rating theory (documented on the theory page): solve a system so rating differences explain score margins, with home and opponent adjustments.
- **Unique edge / what to learn:** The textbook linear-algebra rating. Learn how a global least-squares system differs from Elo (iterative, game-by-game).
- **Track record** (third-party tracked (CFB only); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games (GRD-sort screenshot): Massey ATS 48.9%, wATS 49.7%, pATS 45.9%, GRD 51.16, MAE 12.04. No CLV ledger found on masseyratings.com in this pass.
- **Sample size:** CFB 500 games, 2026 Wk 1-16

#### Natural Stat Trick

- **ID:** `natural-stat-trick` · **Handles:** @NatStatTrick · **Priority:** B · **Category:** data_platform
- **URL:** https://www.naturalstattrick.com/
- **GitHub:** none
- **Sports:** NHL · **Markets:** —
- **Access:** free · **Output:** site tables
- **Already in our pipeline:** no · **Scrapeability:** works (HTML tables; be polite)
- **Methodology:** On-ice and on-ice-adjusted shot/Corsi/xG score-and-venue-adjusted tables. Data platform more than a game-prediction model.
- **Unique edge / what to learn:** Best free public on-ice tabular source for rolling your own NHL ratings.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://www.naturalstattrick.com/): Data site, not a published betting model.

#### NBACapital (internal)

- **ID:** `nbacapital` · **Handles:** — · **Priority:** B · **Category:** model
- **URL:** —
- **GitHub:** https://github.com/girnarholdings/NBACapital
- **Sports:** NBA · **Markets:** props, sides
- **Access:** private (internal) · **Output:** repo / internal log
- **Already in our pipeline:** yes · **Scrapeability:** n/a (private repo)
- **Methodology:** Internal NBA props / sides model (girnarholdings). The 2026-11-22 audit found v5 still losing to the Kalshi market on log-loss.
- **Unique edge / what to learn:** Our own baseline. The honest result: it does not currently beat the market. Use as a calibration target, not a 'learn from the edge' source.
- **Track record** (self-reported (vs Kalshi market); seen 2026-11-22; source: /workspace/NBACapital_audit_handoff.md): Public-landscape audit dated 2026-11-22: v5 Kalshi log-loss 0.540 vs market 0.531 on 29,172 liquid 2026-27 props — does not beat the market. Internal/self-reported against a third-party market.
- **Sample size:** 29,172 liquid 2026-27 props
- **Notes:** Private repo; do not publish internals. Cited because it is already in our pipeline and has a documented market test.

#### ncaahoopR

- **ID:** `ncaahoopr` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://github.com/lbenz730/ncaahoopR
- **GitHub:** https://github.com/lbenz730/ncaahoopR
- **Sports:** CBB · **Markets:** —
- **Access:** free · **Output:** R package
- **Already in our pipeline:** no · **Scrapeability:** works (package)
- **Methodology:** ESPN NCAAB PBP, box, and schedule client (Luke Benz). Data, not a published betting model.
- **Unique edge / what to learn:** Open CBB play-by-play for building KenPom-style ratings yourself.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/lbenz730/ncaahoopR): Data package (232 stars, pushed 2026-02-08). Not a betting model.

#### nfl4th

- **ID:** `nfl4th` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://www.nfl4th.com/
- **GitHub:** https://github.com/nflverse/nfl4th
- **Sports:** NFL · **Markets:** sides
- **Access:** free · **Output:** R package, site
- **Already in our pipeline:** no · **Scrapeability:** works (package)
- **Methodology:** Fourth-down and two-point decision model on nflfastR WP/EP, popularized by Ben Baldwin / open-source football.
- **Unique edge / what to learn:** Best public demonstration of a well-specified WP model used for decisions, not spreads.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nfl4th): Decision-quality model, not a sides ATS product. Record not applicable in the betting-CLV sense.

#### nflscrapR (legacy)

- **ID:** `nflscrapR` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://github.com/maksimhorowitz/nflscrapR
- **GitHub:** https://github.com/maksimhorowitz/nflscrapR
- **Sports:** NFL · **Markets:** —
- **Access:** free · **Output:** R package (unmaintained)
- **Already in our pipeline:** no · **Scrapeability:** legacy; use nflverse instead
- **Methodology:** Predecessor to nflfastR. EPA/WP models described in the Yurko, Ventura, Horowitz paper; code also in ryurko/nflscrapR-models and ryurko/nflWAR.
- **Unique edge / what to learn:** The original open EPA/WP paper and WAR attempt. Superseded for data, still worth reading for model design.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/maksimhorowitz/nflscrapR): Research package, last push 2020-04-03. Not a betting product.

#### nflseedR

- **ID:** `nflseedR` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://github.com/nflverse/nflseedR
- **GitHub:** https://github.com/nflverse/nflseedR
- **Sports:** NFL · **Markets:** futures
- **Access:** free · **Output:** R package
- **Already in our pipeline:** no · **Scrapeability:** works
- **Methodology:** Season and playoff Monte Carlo given team-strength / game-probability inputs.
- **Unique edge / what to learn:** How to turn a game model into playoff/Super Bowl odds without leaking future results.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nflseedR): Simulator library; no published ATS/CLV.

#### nflverse/nfldata

- **ID:** `nfldata` · **Handles:** — · **Priority:** B · **Category:** data_platform
- **URL:** https://github.com/nflverse/nfldata
- **GitHub:** https://github.com/nflverse/nfldata
- **Sports:** NFL · **Markets:** —
- **Access:** free · **Output:** GitHub data
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub)
- **Methodology:** Companion nflverse data/code repo (actively pushed). Related to the nflverse-data release pipeline.
- **Unique edge / what to learn:** Supporting data/code next to nflverse-data releases.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/nflverse/nfldata): Data repo, not a prediction model.

#### Prediction Engine

- **ID:** `prediction-engine` · **Handles:** @Prediction_Eng · **Priority:** B · **Category:** model
- **URL:** https://predictionengine.app/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CBB · **Markets:** sides, totals, props
- **Access:** freemium · **Output:** site tables, performance pages, app
- **Already in our pipeline:** yes · **Scrapeability:** partial (public pages exist; predictionengine.io was a 114-byte placeholder in our Nov 26 probe)
- **Methodology:** Moneyline from Elo (results + preseason roster adjustment, no betting lines). Walk-forward XGBoost for other markets, retrained monthly, run 3x daily. Props: XGBoost mean + normal CDF. Live quarter-checkpoint regressors. Rebounds on NBA are graded vs a model-set line, not a book.
- **Unique edge / what to learn:** Rare public prop hit-rate dashboard plus live in-game models. Hit rate is not EV or CLV — the page itself flags markets that do not clear -110 and warns that rebounds are not a market price.
- **Track record** (self-reported; seen 2026-11-28; source: https://predictionengine.app/nba-performance): NBA 2026-27 performance page, copied 2026-11-28, 37 graded days (Oct 20-Nov 27, 2026): Moneyline Elo side >=70% 76-19 (80.0%); win @ projected margin >=5 108-35 (75.5%); Points model >=65% 413-366 (53.0%); Assists >=65% 540-364 (59.7%); Rebounds >=65% vs own line 166-61 (73.1%, not a market price); DD >=60% 78-32 (70.9%); TD >=30% 4-7 small sample. Self-reported hit rates, not CLV/ROI vs the close. NFL performance URL 404 on 2026-11-28.
- **Sample size:** NBA 2026-27, 37 graded days ending 2026-11-27

#### PropSims

- **ID:** `propsims` · **Handles:** @PropSims · **Priority:** B · **Category:** model
- **URL:** https://propsims.com/
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** free (articles + CSV); some app features may be gated · **Output:** CSV, article, site
- **Already in our pipeline:** yes · **Scrapeability:** works (CSV when posted; fetcher in nfl-models)
- **Methodology:** Player-prop simulation / typical-box projections. CSV medians are the model output; article 'chances' (~50-52%) sometimes contradict the CSV — treat CSV medians as canonical (lesson from 2026-11-26). Typical-box is not always the median.
- **Unique edge / what to learn:** Downloadable prop medians we already match to DK. Learn: trust the file, not the marketing sentence, and distinguish mean vs median vs typical box.
- **Track record** (not public; seen 2026-11-28; source: https://propsims.com/): No public ATS/CLV/hit-rate ledger copied in this pass. Unverified.

#### RAPTOR (FiveThirtyEight, historical)

- **ID:** `raptor-538` · **Handles:** @538 · **Priority:** B · **Category:** model
- **URL:** https://github.com/fivethirtyeight/data/tree/master/nba-raptor
- **GitHub:** https://github.com/fivethirtyeight/data
- **Sports:** NBA · **Markets:** sides, futures
- **Access:** free (archived data) · **Output:** CSV
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub CSVs)
- **Methodology:** Box RAPTOR + on/off RAPTOR blend, then team forecasts. Site is gone; CSVs remain in fivethirtyeight/data.
- **Unique edge / what to learn:** Still the best-documented open NBA impact + forecast pipeline. Historical only.
- **Track record** (unverified; seen 2026-11-28; source: https://github.com/fivethirtyeight/data/tree/master/nba-raptor): Live 538 forecast track record was not re-audited from archives on 2026-11-28. Treat as unverified unless pulled from the data repo or web archives.

#### Sagarin Ratings (Jeff Sagarin)

- **ID:** `sagarin` · **Handles:** — · **Priority:** B · **Category:** model
- **URL:** https://sagarin.com/
- **GitHub:** none
- **Sports:** NFL, NBA, CFB, CBB · **Markets:** sides, totals
- **Access:** free · **Output:** site table (USA Today / sagarin.com)
- **Already in our pipeline:** no · **Scrapeability:** works (HTML; historically brittle)
- **Methodology:** Classic predictor + gold/pure points ratings (iterative / least-squares family). Long-running public ratings.
- **Unique edge / what to learn:** Historical baseline. 2026 CFBPicker: Sagarin Golden ATS 49.3%, Predictor 48.7% — at or below market.
- **Track record** (third-party tracked (CFB only); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16 (GRD sheet): Sagarin Golden ATS 49.3%, Sagarin Predictor ATS 48.7%. Third-party tracked. No CLV ledger found.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### sebastianBP26 nfl_probability_engine

- **ID:** `sebastian-nfl-engine` · **Handles:** — · **Priority:** B · **Category:** model
- **URL:** https://github.com/sebastianBP26/nfl_probability_engine
- **GitHub:** https://github.com/sebastianBP26/nfl_probability_engine
- **Sports:** NFL · **Markets:** sides
- **Access:** free · **Output:** GitHub
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub)
- **Methodology:** Open NFL win-probability / engine repo (10 stars, pushed 2026-11-24). Inspect the repo for the exact technique before citing it as Elo vs ML.
- **Unique edge / what to learn:** Recent public engine to read alongside josh-silverman. Small community project — not a published betting ledger.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/sebastianBP26/nfl_probability_engine): No betting ATS/CLV ledger in this pass. n/a as a public record.

#### SportsLine

- **ID:** `sportsline` · **Handles:** @SportsLine · **Priority:** B · **Category:** model
- **URL:** https://www.sportsline.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** paid (some free teases) · **Output:** site, video
- **Already in our pipeline:** no · **Scrapeability:** paywall
- **Methodology:** CBS SportsLine simulation / computer projections (methods not independently audited here).
- **Unique edge / what to learn:** CFBPicker 2026: ATS 52.2% — mid-pack among the leaders, behind JP+/SP+/Power Rank/University Foot-Ball.
- **Track record** (third-party tracked (CFB only); seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: SportsLine ATS 52.2%. NFL/NBA/NHL/CBB records not copied from sportsline.com (paywall). Third-party CFB only.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### TeamRankings

- **ID:** `teamrankings` · **Handles:** @TeamRankings · **Priority:** B · **Category:** model
- **URL:** https://www.teamrankings.com/
- **GitHub:** none
- **Sports:** NFL, NBA, CFB, CBB · **Markets:** sides, totals
- **Access:** freemium · **Output:** site tables, predictive ratings
- **Already in our pipeline:** no · **Scrapeability:** partial (HTML; used in older bets-nov8 pulls)
- **Methodology:** Predictive ratings and extensive split/ATS databases. Line-movement ATS tables are market studies, not a single model claim.
- **Unique edge / what to learn:** Excellent historical split library for research (ATS by rest, spread, movement). The computer ratings themselves were not methodology-reviewed in this pass.
- **Track record** (not public; seen 2026-11-28; source: https://www.teamrankings.com/): No single TeamRankings model ATS/CLV was copied from a results page on 2026-11-28. Do not treat site marketing as a record. CFBPicker did not list a TeamRankings row on the screenshots we have.

#### University Foot-Ball

- **ID:** `university-football` · **Handles:** @Unive_FootBall · **Priority:** B · **Category:** model
- **URL:** https://x.com/Unive_FootBall
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB model on BetBoltWatch / CFBPicker. Methods not independently documented in this pass.
- **Unique edge / what to learn:** Tied for 3rd on the 2026 CFBPicker ATS sort (52.5%).
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16, 500 games: University Foot-Ball ATS 52.5%. Third-party tracked.
- **Sample size:** 500 FBS games, 2026 Wk 1-16

#### Alex Monahan

- **ID:** `alex-monahan` · **Handles:** @alexmonahan · **Priority:** C · **Category:** model
- **URL:** https://x.com/alexmonahan
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** paid / OddsJam-adjacent writing · **Output:** tweet, newsletter, OddsJam tools
- **Already in our pipeline:** no · **Scrapeability:** 403 / paywall (OddsJam)
- **Methodology:** Market-comparison / +EV education and tooling, historically associated with OddsJam-style screens. The 2026-11-22 audit treated this as market comparison, not a proprietary projection model (OddsJam 403 from our IPs).
- **Unique edge / what to learn:** Learn CLV as a concept and how +EV screens work — but the screen itself is an aggregator, not a model. See OddsJam exclusion row.
- **Track record** (unverified; seen 2026-11-28; source: https://x.com/alexmonahan): No personal model ATS/CLV ledger copied independent of OddsJam-style products. Unverified as a modeler record.
- **Notes:** Do not ingest OddsJam ev screens into the model pipeline.

#### Alpha Sports Insights / similar prop tools

- **ID:** `alphasportsinsights` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** —
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** unknown · **Output:** site
- **Already in our pipeline:** no · **Scrapeability:** unknown
- **Methodology:** Named in prior briefs as a props destination (AlphaSI). A stable public model URL and ledger were not confirmed on 2026-11-28.
- **Unique edge / what to learn:** Placeholder to avoid dropping a previously mentioned source; do not treat as verified.
- **Track record** (unverified; seen 2026-11-28; source: —): No ledger or stable methodology page copied. Unverified.

#### Beta_Rank

- **ID:** `beta-rank` · **Handles:** @beta_rank_fb · **Priority:** C · **Category:** model
- **URL:** https://x.com/beta_rank_fb
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB rating on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** Near market on 2026 board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: Beta_Rank ATS 50.2% (495 results on the screenshot). Third-party tracked.
- **Sample size:** 495 results, 2026 Wk 1-16

#### Blue Chip Analytics

- **ID:** `blue-chip` · **Handles:** @BlueChipAnalyt · **Priority:** C · **Category:** model
- **URL:** https://x.com/BlueChipAnalyt
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB model on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** Near market on 2026 board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: Blue Chip ATS 50.2%. Third-party tracked.
- **Sample size:** 500 FBS games

#### CFB Geek

- **ID:** `cfb-geek` · **Handles:** @CFB_Geek · **Priority:** C · **Category:** model
- **URL:** https://x.com/CFB_Geek
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB model on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** Mid-pack 2026 CFBPicker ATS.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: CFB Geek ATS 51.2%. Third-party tracked.
- **Sample size:** 500 FBS games

#### cfbpredictor / SatAnalytics / related BetBoltWatch CFB models

- **ID:** `cfbpredictor` · **Handles:** @cfbpredictor, @SatAnalytics, @TripsG11_, @slate_fluker, @Room44B, @OddsTrader_, @statsowar, @CFPResumeRanks, @jhnhrris, @Collin1 · **Priority:** C · **Category:** model
- **URL:** https://x.com/i/lists/2117257666732884322
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X list only
- **Methodology:** Additional BetBoltWatch list members (list id 2117257666732884322, 31 members fetched 2026-11-28). Some may also appear as individual CFBPicker rows; methods were not independently documented in this pass. statsowar is Parker Fleming.
- **Unique edge / what to learn:** Watch list for additional CFB model tweets. Do not treat list membership as a verified ATS record.
- **Track record** (unverified; seen 2026-11-28; source: https://x.com/i/lists/2117257666732884322): Individual ATS figures were not copied for these leftover handles on 2026-11-28. Check CFBPicker before citing a record. Unverified here.
- **Notes:** BetBoltWatch members already given their own rows (Sasser, JP+, University Foot-Ball, Ryder, PEARatings, Blue Chip, TShoeIndex, CFB Geek, Beta_Rank, McIllece, DRatings, Power Rank, SportsLine, Massey, ESPN_BillC, TeamRankings, Action Network, TheModelManSam, jakevenomapp, PDawg206) are not duplicated here.

#### DFS Kitchen

- **ID:** `dfskitchen` · **Handles:** @dfskitchen · **Priority:** C · **Category:** model
- **URL:** https://x.com/dfskitchen
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** free / X (site if any not confirmed) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** DFS / prop projections posted on X. Methods not independently documented.
- **Unique edge / what to learn:** Watch-list projection account.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/dfskitchen): No public ATS/CLV ledger copied in this pass.

#### FantasyPros (ECR / projections)

- **ID:** `fantasypros` · **Handles:** @FantasyPros · **Priority:** C · **Category:** model
- **URL:** https://www.fantasypros.com/
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** freemium · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (fetcher in nfl-models)
- **Methodology:** Expert-consensus rankings and aggregated fantasy projections. Consensus of humans, not a single statistical model.
- **Unique edge / what to learn:** A prior for injured/unclear roles. Not a CLV source.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://www.fantasypros.com/): Consensus rankings, not a betting ledger.

#### Football Gold

- **ID:** `football-gold` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** https://www.footballgold.com/
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals, props
- **Access:** unknown (403) · **Output:** site
- **Already in our pipeline:** yes · **Scrapeability:** 403
- **Methodology:** Not reviewed — site returned 403 in the 2026-11-26 props catalog probe.
- **Unique edge / what to learn:** On the historical X watch list only.
- **Track record** (not public; seen 2026-11-28; source: https://www.footballgold.com/): No record copied; site blocked.

#### G3

- **ID:** `g3-cfb` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (via CFBPicker) · **Output:** tracker
- **Already in our pipeline:** no · **Scrapeability:** Tableau only
- **Methodology:** CFBPicker-tracked model. Methods and home URL not independently confirmed in this pass.
- **Unique edge / what to learn:** Listed on the 2026 board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: G3 ATS 50.8%. Third-party tracked.
- **Sample size:** 500 FBS games

#### Haslametrics (John H. Wetzel / related)

- **ID:** `haslametrics` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** https://haslametrics.com/
- **GitHub:** none
- **Sports:** CBB · **Markets:** sides
- **Access:** free · **Output:** site table
- **Already in our pipeline:** no · **Scrapeability:** unknown
- **Methodology:** Long-running CBB predictive ratings / predicted scores. Methods not independently audited in this pass.
- **Unique edge / what to learn:** Another public CBB computer to compare against KenPom/Torvik.
- **Track record** (unverified; seen 2026-11-28; source: https://haslametrics.com/): No ATS/CLV ledger copied in this pass. Unverified.

#### hedging_henry

- **ID:** `hedging-henry` · **Handles:** @hedging_henry · **Priority:** C · **Category:** model
- **URL:** https://x.com/hedging_henry
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** yes · **Scrapeability:** X only
- **Methodology:** X-only; ingest only when a number is posted.
- **Unique edge / what to learn:** Watch-list handle. Not a documented model.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/hedging_henry): No public ledger copied in this pass.

#### Jake Venom

- **ID:** `jake-venom` · **Handles:** @jakevenomapp · **Priority:** C · **Category:** model
- **URL:** https://x.com/jakevenomapp
- **GitHub:** none
- **Sports:** NFL, NBA, CFB · **Markets:** sides, props
- **Access:** free (X / app) · **Output:** tweet, app
- **Already in our pipeline:** yes · **Scrapeability:** X / app (not in fetchers)
- **Methodology:** On BetBoltWatch and the trusted list. Methods and a citable ledger were not recaptured on 2026-11-28.
- **Unique edge / what to learn:** Popular model/app account. Do not cite a win rate until a lock-then-grade page is copied.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/jakevenomapp): No citable ATS/CLV ledger copied on 2026-11-28. Not public in this catalog.

#### Matt Waldman / Footballguys (and Waldman sims)

- **ID:** `waldman` · **Handles:** @MattWaldman · **Priority:** C · **Category:** model
- **URL:** https://footballguys.com/
- **GitHub:** none
- **Sports:** NFL · **Markets:** props, futures
- **Access:** paid / X posts · **Output:** tweet, site (Footballguys)
- **Already in our pipeline:** yes · **Scrapeability:** 403/SSL/X-only
- **Methodology:** Occasional NFL sim or film/scouting-driven projections posted on X. No standalone public model site found in the 2026-11-22 audit. waldmanpublishing.com SSL-failed in our Nov 26 probe.
- **Unique edge / what to learn:** Scouting voice, not a reproducible model. Only ingest when a numeric projection is posted.
- **Track record** (not public; seen 2026-11-28; source: https://footballguys.com/): No public ATS/CLV ledger. Unverified.

#### McIllece Sports

- **ID:** `mcillece` · **Handles:** @mcillecesports · **Priority:** C · **Category:** model
- **URL:** https://x.com/mcillecesports
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB model on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** Below break-even on the 2026 ATS board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: McIllece ATS 49.8%. Third-party tracked.
- **Sample size:** 500 FBS games

#### mcmacdonald/expected-goals-models

- **ID:** `mcmacdonald-xg` · **Handles:** — · **Priority:** C · **Category:** data_platform
- **URL:** https://github.com/mcmacdonald/expected-goals-models
- **GitHub:** https://github.com/mcmacdonald/expected-goals-models
- **Sports:** NHL · **Markets:** sides
- **Access:** free · **Output:** GitHub
- **Already in our pipeline:** no · **Scrapeability:** works (GitHub)
- **Methodology:** Open expected-goals model implementations (0 stars, pushed 2026-03-10). Educational xG code.
- **Unique edge / what to learn:** Readable xG code to compare with MoneyPuck's closed GBM.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://github.com/mcmacdonald/expected-goals-models): Research repo, not a betting ledger.

#### MySpariEdge

- **ID:** `myspariedge` · **Handles:** @MySpariEdge · **Priority:** C · **Category:** model
- **URL:** https://x.com/MySpariEdge
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props, sides
- **Access:** free (X) / possible site · **Output:** tweet
- **Already in our pipeline:** yes · **Scrapeability:** X only
- **Methodology:** On the nfl-models trusted X list. Methods and a dedicated model page were not independently documented in this pass.
- **Unique edge / what to learn:** Watch-list only until a numeric board is captured.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/MySpariEdge): No public ledger copied in this pass.

#### NBA model / props X handles (watch list)

- **ID:** `nba-handle-watchlist` · **Handles:** @sammodelmanhoop · **Priority:** C · **Category:** model
- **URL:** https://x.com/sammodelmanhoop
- **GitHub:** none
- **Sports:** NBA · **Markets:** sides, props
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** yes · **Scrapeability:** X only
- **Methodology:** NBA-side accounts already tied to models with their own rows (Sam, Sasser, ClosingLine, Prediction Engine, PropSims) plus any additional NBA handles collected in nov22 audits. Do not invent extra ATS from tweets.
- **Unique edge / what to learn:** Use only when a numeric projection is posted.
- **Track record** (unverified; seen 2026-11-28; source: https://x.com/sammodelmanhoop): No additional standalone NBA ATS/CLV ledgers were copied for leftover handles on 2026-11-28. See Sam / PE / ClosingLine / Sasser rows.

#### OddsShark / Covers computer picks

- **ID:** `oddsshark-covers` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** https://www.oddsshark.com/nfl/computer-picks
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals
- **Access:** free · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (with redirects to Covers)
- **Methodology:** Computer predicted scores. OddsShark NFL/NBA computer pages now redirect to Covers. No methodology reviewed.
- **Unique edge / what to learn:** Long-running predicted-score table. Treat as a weak additional vote, not a research model.
- **Track record** (unverified; seen 2026-11-28; source: https://www.covers.com/picks/nba): No model methodology or CLV ledger reviewed. Covers also hosts tout/expert content — keep the computer table separate from expert picks.

#### PEARatings

- **ID:** `pearatings` · **Handles:** @PEARatings · **Priority:** C · **Category:** model
- **URL:** https://x.com/PEARatings
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB rating on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** One of the weaker 2026 CFBPicker rows — useful as a negative control, not a study target.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: PEARatings ATS 47.7%. Third-party tracked.
- **Sample size:** 500 FBS games

#### Props Made Easy

- **ID:** `props-made-easy` · **Handles:** — · **Priority:** C · **Category:** model
- **URL:** https://www.propsmadeeasy.com/
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** freemium / paid · **Output:** site
- **Already in our pipeline:** no · **Scrapeability:** unknown / possible paywall
- **Methodology:** Prop projection / tool site referenced in prior briefs. Methods and a public ledger were not independently audited on 2026-11-28.
- **Unique edge / what to learn:** Named in the catalog brief as a props destination to track.
- **Track record** (not public; seen 2026-11-28; source: https://www.propsmadeeasy.com/): No ATS/hit-rate/CLV ledger copied in this pass. Unverified.

#### RotoWire projections

- **ID:** `rotowire` · **Handles:** @RotoWire · **Priority:** C · **Category:** model
- **URL:** https://www.rotowire.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** props
- **Access:** freemium · **Output:** site table
- **Already in our pipeline:** yes · **Scrapeability:** works (NFL DK proj fetcher in nfl-models)
- **Methodology:** Editorial + projection tables (DFS/season-long). Not a published probabilistic betting model. We already scrape DK-facing NFL projections as a consensus input.
- **Unique edge / what to learn:** Coverage and injury-aware point projections, not an edge model.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://www.rotowire.com/): Not a betting ATS/CLV product.

#### Ryder Analytics

- **ID:** `ryder` · **Handles:** @RyderAnalytics · **Priority:** C · **Category:** model
- **URL:** https://x.com/RyderAnalytics
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB model on BetBoltWatch / CFBPicker.
- **Unique edge / what to learn:** Near market on 2026 board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: Ryder ATS 50.2%. Third-party tracked.
- **Sample size:** 500 FBS games

#### The Handle Report

- **ID:** `handle-report` · **Handles:** @TheHandleReport · **Priority:** C · **Category:** market_data
- **URL:** https://x.com/TheHandleReport
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** yes · **Scrapeability:** X only
- **Methodology:** Handle/ticket and line-move color. Market tape, not a fundamentals model.
- **Unique edge / what to learn:** Use as a sharp-action flag, not as a projection.
- **Track record** (n/a (data/model platform); seen 2026-11-28; source: https://x.com/TheHandleReport): Not a model record.

#### TShoeIndex

- **ID:** `tshoeindex` · **Handles:** @TShoeIndex · **Priority:** C · **Category:** model
- **URL:** https://x.com/TShoeIndex
- **GitHub:** none
- **Sports:** CFB · **Markets:** sides
- **Access:** free (X) · **Output:** tweet
- **Already in our pipeline:** no · **Scrapeability:** X only
- **Methodology:** Public CFB rating on BetBoltWatch / CFBPicker. Methods not independently documented.
- **Unique edge / what to learn:** Solid mid-pack public model on the 2026 CFBPicker board.
- **Track record** (third-party tracked; seen 2026-11-25; source: https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings): CFBPicker 2026 Wk 1-16: TShoeIndex ATS 51.0%. Third-party tracked.
- **Sample size:** 500 FBS games (row on 2026 board)

#### Warren Sharp / Sharp Football Analysis

- **ID:** `warren-sharp` · **Handles:** @SharpFootball · **Priority:** C · **Category:** model
- **URL:** https://www.sharpfootballanalysis.com/
- **GitHub:** none
- **Sports:** NFL · **Markets:** sides, totals, props
- **Access:** paid (analysis); some free charts · **Output:** site, newsletter, tweet
- **Already in our pipeline:** yes · **Scrapeability:** paywall
- **Methodology:** Situational NFL analysis, personnel/scheme splits, charting-driven. Not a single published probability model in the Sasser/nfelo sense.
- **Unique edge / what to learn:** Scheme and situation context that a raw EPA average will miss.
- **Track record** (not public; seen 2026-11-28; source: https://www.sharpfootballanalysis.com/): No public model ATS/CLV ledger copied in this pass. Paid product; treat claimed records as unverified unless locked on a third-party tracker.
- **Notes:** On the X watch list; numbers only when a public chart posts a projection.

#### WhizardData

- **ID:** `whizarddata` · **Handles:** @WhizardData · **Priority:** C · **Category:** model
- **URL:** https://x.com/WhizardData
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** free (X) / possible site · **Output:** tweet, site (if posted)
- **Already in our pipeline:** yes · **Scrapeability:** X only / unknown site
- **Methodology:** On the trusted X list. No methodology or ledger copied in this pass.
- **Unique edge / what to learn:** Watch-list prop account.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/WhizardData): No public ledger copied in this pass.

#### xEP (expected points / props handle)

- **ID:** `xep` · **Handles:** @xEP · **Priority:** C · **Category:** model
- **URL:** https://x.com/xEP
- **GitHub:** none
- **Sports:** NFL, NBA · **Markets:** props
- **Access:** free (X) · **Output:** tweet, images
- **Already in our pipeline:** yes · **Scrapeability:** X only (images often not machine-readable)
- **Methodology:** Expected-points / prop graphics posted on X. An SGP image ingested on 2026-11-26 was not model output — do not treat graphics as projections unless a number is clearly a model mean/median.
- **Unique edge / what to learn:** Watch-list prop voice. High caution on image posts.
- **Track record** (not public; seen 2026-11-28; source: https://x.com/xEP): No public ledger copied in this pass.

### Aggregators — excluded

These are listed so they are not mistaken for models. They are **not** in the pipeline.

#### OddsJam

- **ID:** `oddsjam` · **Handles:** @OddsJam · **Priority:** excluded · **Category:** aggregator_excluded
- **URL:** https://oddsjam.com/
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** paid · **Output:** site, API
- **Already in our pipeline:** no · **Scrapeability:** 403 / paywall
- **Methodology:** Cross-book +EV / line-shopping and positive-EV screens. Market aggregation, not an independent projection model.
- **Unique edge / what to learn:** Excluded from the model pipeline by standing workflow. Useful conceptually for CLV/line shopping, not as a 'model' to clone.
- **Track record** (aggregator - excluded; seen 2026-11-28; source: https://oddsjam.com/): Aggregator — excluded. Any marketing ROI is a function of line shopping and holds, not a proprietary forecast. Not copied.

#### PBA-style / other +EV aggregator screens

- **ID:** `pba-style` · **Handles:** — · **Priority:** excluded · **Category:** aggregator_excluded
- **URL:** —
- **GitHub:** none
- **Sports:** NFL, NBA, NHL, CFB, CBB · **Markets:** sides, totals, props
- **Access:** paid / various · **Output:** site, app
- **Already in our pipeline:** no · **Scrapeability:** n/a
- **Methodology:** Positive-EV / middle / arbitrage scanners that compare books rather than project a fair line from sports data. Includes tools in the same class as OddsJam even when branded differently.
- **Unique edge / what to learn:** Excluded. Do not ingest as model-backed projections.
- **Track record** (aggregator - excluded; seen 2026-11-28; source: —): Aggregator — excluded. No model record.

## GitHub repositories

Metadata pulled from the GitHub API on 2026-11-28. `pushed_at` is converted from UTC to America/New_York. 26 unique repos.

| Repo | Stars | Last push (ET) | Language | What it implements |
| --- | ---: | --- | --- | --- |
| [fivethirtyeight/data](https://github.com/fivethirtyeight/data) | 17505 | 2025-02-25 2:40 PM ET | Jupyter Notebook | Historical 538 sports model outputs: NFL Elo, NBA RAPTOR, soccer SPI, etc. Site is defunct. |
| [swar/nba_api](https://github.com/swar/nba_api) | 3907 | 2026-11-24 11:14 PM ET | Python | Python client for stats.nba.com endpoints (box, PBP, tracking when available). |
| [nflverse/nflfastR](https://github.com/nflverse/nflfastR) | 559 | 2026-11-28 2:07 PM ET | R | NFL play-by-play scrape plus EPA, win probability, completion probability, and expected YAC models. |
| [maksimhorowitz/nflscrapR](https://github.com/maksimhorowitz/nflscrapR) | 558 | 2020-04-02 9:25 PM ET | R | Legacy NFL PBP scraper; predecessor to nflfastR (last push 2020). |
| [nflverse/nflverse-data](https://github.com/nflverse/nflverse-data) | 452 | 2026-11-28 6:12 AM ET | R | Automated parquet/CSV/RDS releases of nflverse tables, including historical closing lines. |
| [ryurko/nflscrapR-data](https://github.com/ryurko/nflscrapR-data) | 389 | 2020-03-02 6:41 PM ET | HTML | Legacy nflscrapR data dumps (superseded by nflverse-data). |
| [nflverse/nfldata](https://github.com/nflverse/nfldata) | 380 | 2026-11-28 6:45 PM ET | R | Companion nflverse data/code repository (actively maintained). |
| [nflverse/nflreadpy](https://github.com/nflverse/nflreadpy) | 253 | 2026-10-30 4:57 PM ET | Python | Python port of nflreadr — the usual Python path onto nflverse tables. |
| [lbenz730/ncaahoopR](https://github.com/lbenz730/ncaahoopR) | 232 | 2026-02-08 1:27 PM ET | R | ESPN NCAAB play-by-play and box client (Luke Benz). |
| [CFBD/cfbd-python](https://github.com/CFBD/cfbd-python) | 222 | 2026-11-14 10:16 AM ET | Python | Official Python client for the CollegeFootballData API (games, PBP, lines, SP+). |
| [sportsdataverse/hoopR](https://github.com/sportsdataverse/hoopR) | 158 | 2026-11-28 10:34 AM ET | R | Men's basketball (NBA + NCAAB) PBP and box dumps in R. |
| [nflverse/nflreadr](https://github.com/nflverse/nflreadr) | 117 | 2026-11-28 6:35 AM ET | R | R client for nflverse-data releases (PBP, schedules with closing lines, rosters, NGS). |
| [sportsdataverse/cfbfastR](https://github.com/sportsdataverse/cfbfastR) | 114 | 2026-11-28 10:35 AM ET | R | College football PBP, EPA/PPA, and CFBD wrappers in R. |
| [danmorse314/hockeyR](https://github.com/danmorse314/hockeyR) | 54 | 2024-03-14 11:17 PM ET | R | NHL data package plus package xG models (hockeyR-models). |
| [sportsdataverse/wehoop](https://github.com/sportsdataverse/wehoop) | 52 | 2026-11-28 10:28 AM ET | R | Women's basketball PBP client in R (out of the five-sport focus but listed for completeness). |
| [ryurko/nflscrapR-models](https://github.com/ryurko/nflscrapR-models) | 40 | 2018-09-18 4:13 PM ET | R | Original EPA/WP model code accompanying the Yurko/Ventura/Horowitz work. |
| [sportsdataverse/fastRhockey](https://github.com/sportsdataverse/fastRhockey) | 39 | 2026-11-28 10:27 AM ET | R | Tidy hockey PBP/box for NHL and other leagues. |
| [ryurko/nflWAR](https://github.com/ryurko/nflWAR) | 37 | 2018-09-18 4:14 PM ET | R | Offensive WAR attempt on nflscrapR (2018). Historical methods paper companion. |
| [nflverse/nflseedR](https://github.com/nflverse/nflseedR) | 36 | 2026-11-16 6:52 AM ET | R | Season and playoff Monte Carlo given team-strength / game-probability inputs. |
| [nflverse/nflplotR](https://github.com/nflverse/nflplotR) | 26 | 2026-11-20 8:16 AM ET | R | ggplot2 helpers for NFL analysis plots. Not a prediction model. |
| [nflverse/nfl4th](https://github.com/nflverse/nfl4th) | 25 | 2026-11-28 8:48 AM ET | R | Fourth-down and two-point decision model on nflfastR WP/EP (Baldwin et al.). |
| [sebastianBP26/nfl_probability_engine](https://github.com/sebastianBP26/nfl_probability_engine) | 10 | 2026-11-24 4:34 PM ET | Jupyter Notebook | Small open NFL result-forecasting engine (inspect before citing a technique). |
| [guga31bb/nflfastR](https://github.com/guga31bb/nflfastR) | 3 | 2020-04-28 8:32 AM ET | — | Historical fork/early nflfastR (Ben Baldwin). Use nflverse/nflfastR. |
| [nflverse/gsisdecoder](https://github.com/nflverse/gsisdecoder) | 2 | 2021-06-30 12:04 PM ET | C++ | Utility to decode NFL GSIS player IDs. Not a prediction model. |
| [josh-silverman/nfl-ats-predictor](https://github.com/josh-silverman/nfl-ats-predictor) | 0 | 2026-11-28 4:08 PM ET | Python | Leakage-safe Elo + starting-QB NFL win model, walk-forward 2019-2025, locked live 2026 ledger that trails the market. |
| [mcmacdonald/expected-goals-models](https://github.com/mcmacdonald/expected-goals-models) | 0 | 2026-03-10 7:47 PM ET | R | Educational replications of hockey expected-goals models in R. |

Notable 404s from this pass (do not invent URLs): `nickwan/nfelo` (nfelo has no official public repo we found), `APanalytics/DARKO`, `CollegeFootballData/cfbd-python` (correct org is `CFBD`), `danmorsecode/hockeyR` (correct is `danmorse314/hockeyR`). No official MoneyPuck GitHub found.

## Gaps and unverifiable items

- **Almost no third-party betting-tracker verification.** Action Network / BetStamp / Pikkit-verified CLV for these modelers was not found. nfelo, Sam, Prediction Engine, and ClosingLine ledgers are self-reported (Sam at least locks the line first). CFBPicker is the main third-party *model* tracker, and it has no CLV column.
- **KenPom, Torvik, EvanMiya, DARKO, EPM, MoneyPuck, Evolving-Hockey** publish excellent methods and (in some cases) projection error or AUC, but not a betting ATS/CLV ledger we could copy. Do not back-solve a fake ATS from blog tables.
- **Jake Venom, OddsTrader, Room44, WhizardData, Props Made Easy, xEP, MySpariEdge, Football Gold, Waldman, AlphaSI, hedging_henry, and leftover BetBoltWatch handles** have no citable ledger in this pass. Treat as watch-list only.
- **Prediction Engine** NFL performance URL 404 on 2026-11-28. NBA hit rates include a high-confidence ML tier (not a flat ATS) and a rebounds line that is not a market price.
- **Armchair Logan** public record starts Week 8 2026 per the operator; figures were not recaptured on 2026-11-28.
- **ClosingLine** 70/69 is SU accuracy vs the favorite, not ATS or CLV, and is one NBA season.
- **FiveThirtyEight** live forecasts are gone; only historical CSVs remain. Accuracy claims were not re-audited from archives.
- **NHL betting records are thin.** MoneyPuck AUC is not a sides CLV. DRatings/Dimers/SportsLine hockey cards were not independently graded here.
- **CFBPicker screenshots** cover 2026 Wk 1–16 as of 2026-11-25 (dashboard last published Nov 19, 2026). ATS percentages will move. Some BetBoltWatch members may have CFBPicker rows we did not isolate on the crop.
- **NBACapital** failed its own market test (log-loss 0.540 vs 0.531). The 2026-11-22 audit’s older Sam NBA 104–99–2 figure is superseded by the 2026-11-28 live page (140–139–2).
- **SportsLine, Warren Sharp, and some TeamRankings / Dimers pages** are paywalled; only the CFBPicker SportsLine row was copied.
- Pipeline GitHub for nfl-models itself was previously left local and is not treated as a public methods repo.

## Source notes

- Started from `/workspace/nfl-models` (README, WORKFLOW, fetchers), `/workspace/nov22`, `/workspace/nov25`, `/workspace/nov26`, `/workspace/NBACapital_audit_handoff.md`, `/workspace/sports-model-handoff`, CFBPicker screenshots under `/workspace/pdawg-thread/` and `/workspace/pdawg-cfbpicker.png`, and the BetBoltWatch X list `2117257666732884322` (31 members, fetched 2026-11-28).
- No posts were made to X. No bets were placed.

