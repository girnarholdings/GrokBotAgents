# ConvexAF memory

_Exported 2026-11-30 (America/New_York) from the Grok Bot agent's durable memory. Secrets, contact details and credentials are not stored here._

## User profile
- Operates as **Girnar Research**; GitHub account `girnarholdings`; name Thakkar.
- Owns the repo `girnarholdings/betting-data`.
- Posts slips from X account `@girnar_research`.
- Separate X login `ktrading` holds saved betting posts; X handle `@KTRading707` (its bookmarks are mostly trading/tech).

## Behavior rules
- **Every slip run includes a fresh X sweep**: tweets under 5h old from all catalog handles plus the BetBoltWatch list, with an X-alpha table. Surface picks in chat. **Never post to X unasked.**
- **Adversarial pass on every leg**: ESPN news, injuries, lineups, beat reporters, weather, bear case, plus keyless Kalshi / Polymarket prices. Don't blindly trust the models.
- `/workspace/model-catalog/` is the **pinned master index** of models and props sources; edit it on demand with `catalog_cli.py` (search, show, list, add, edit, add-note, add-dataset, rebuild, validate, remove, remove-dataset).
- NFL slate picks use the `/workspace/nfl-models` retrieval package plus the full props-model list; 2–3 leg slips covering anytime TD, rushing, receiving, passing and first TD.
- Include **Armchair Logan** in the model list. Use the **full model + X list** for consensus.
- Find high-info X accounts (Jake Venom, Alex Monahan, David Sasser, Sam the Model Man, All in Abe) and cross-match their picks with the models.
- **Reject aggregator EV sites** (OddsJam/PBA-style screens). Model-backed intel only.
- Consider NFL and NBA; verify live odds and fair EV honestly.
- **No public `@Playbook` tag without explicit approval.**
- BetBoltWatch list and CFBPicker are the primary free-alpha sources.
- Conservative **+300 to +500** high-confluence parlays with honest EV and verified odds.
- Use **Playbook links, no DraftKings branding**.
- Dashboards render with **live Kalshi / Polymarket prices fetched at render time**; stale fallbacks are labeled STALE with their time.
- Never place bets. Wants deep, broad research.

## World libraries

### Armchair Logan
- Runs an NFL model at https://football.armchairlogan.workers.dev/; added to the NFL multi-model source list on 2026-11-26.

### BetBoltWatch (X list)
- X list id `2117257666732884322` on `@KTRading707`, tracking CFBPicker and model free-alpha accounts: thepowerrank, Collin1, ActionNetworkHQ, davidsasser, JPPlusCFB, Unive_FootBall, ESPN_BillC, TripsG11_, BlueChipAnalyt, CFB_Geek, jhnhrris, SportsLine, TShoeIndex, slate_fluker, DRatings, RyderAnalytics, masseyratings, PEARatings, PDawg206, TheModelManSam, CFPResumeRanks, OddsTrader_, Room44B, SatAnalytics, TeamRankings, bcfremeau (FEI), beta_rank_fb, mcillecesports, cfbpred.
- CFB model/rating sources with no verified X account: Congrove, Wilson Ratings, Moore Ratings, SportsRatings, Dylan Jaynes, Harville, LAZ Index, CFB Professor, Billingsley, ESPN FPI, PiRate, Dokter Entropy, Sagarin, Line MCS/Open.

### Sports-betting X sources
- Seed handles: @jakevenomapp (Jake Venom), @AllInAbe, @davidsasser, @TheModelManSam, @AlexMonahaqyrt / @amonahan_bets (Alex Monahan), @Playbook for betslips. Sports bookmarks likely on the `ktrading` X account.
- Expanded NFL/general model accounts: @Prediction_Eng (20k sims, grades/passes), @WhizardData (prop model vs line), @the_waldman (sims, passes when no edge), @hedging_henry (unit-sized tracked angles), @MySpariEdge (model win probs), @Football__Gold (composite/totals), @closinglineus (sims vs market), @DataInPlay (EPA research, no picks), line-move @TheHandleReport. Skip hype/promo: MattyChucks, MilesParker, RealStraightFP, ThePlaybookTM.
- NBA: @xEP_Network (projection vs line gaps), @Prediction_Eng (NBA sims), @PropabilityBets (timestamped props), @the_oneconstant, @gfrankbets; maybe @currythecreator and @KyleBetting (first basket). AllInAbe is promo-only for NBA; skip FoolsEdge8 and TeejTradez.

### Parker Fleming
- On CFBPicker boards maps to X @statsowar (VP of football strategy, Dropback HQ); on the BetBoltWatch list. Skip @blizzardperf (paid Discord tout).

### Sports model source catalog (workstream)
- Built 2026-11-28: 81 sports model/props sources and 26 GitHub repos (NBA, NFL, NHL, CFB, CBB; methodology, GitHub, verified ATS/CLV records) at `/workspace/model-catalog/` — mirrored here in `catalog/`. Master source list for multi-model sweeps.
- Counts: NFL 45, NBA 36, CFB 32, CBB 21, NHL 18; 25 in pipeline; 19 with GitHub.
- Best to learn from: nfelo, CFBPicker (JP+/SP+/Power Rank), ClosingLine, nflverse, KenPom/Torvik/EvanMiya, DARKO/EPM, MoneyPuck/Evolving-Hockey, Sam's Models.

## Methods (quick reference)
- Normal approximation: spread SD 13, total SD 13.5. Anytime TD P = 1 − e^(−xTD). First TD = player share of game TDs.
- Consensus: model count per side; average model probability vs vig-inclusive implied; flag same-game correlation (odds multiplied straight are not SGP-priced).
