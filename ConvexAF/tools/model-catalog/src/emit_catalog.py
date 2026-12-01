#!/usr/bin/env python3
"""Emit catalog.json, catalog.csv, catalog.xlsx, CATALOG.md, github_repos.csv."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

from schema import GENERATED, SEEN, SEEN_CFBPICKER, SEEN_NBA_AUDIT
import entries_data, entries_nfl, entries_cfb, entries_cbb_nba, entries_nhl_props, entries_other, entries_extra

ROOT = Path("/workspace/model-catalog")
RAW = ROOT / "raw" / "github_repos.json"
ET = ZoneInfo("America/New_York")

REQUIRED = [
    "id", "name", "handles", "url", "github_url", "sports", "market_types",
    "access", "output_format", "methodology", "unique_edge", "track_record",
    "scrapeability", "already_in_our_pipeline", "priority_tier",
]

IMPLEMENTS = {
    "nflverse/nflfastR": "NFL play-by-play scrape plus EPA, win probability, completion probability, and expected YAC models.",
    "nflverse/nflreadr": "R client for nflverse-data releases (PBP, schedules with closing lines, rosters, NGS).",
    "nflverse/nflreadpy": "Python port of nflreadr — the usual Python path onto nflverse tables.",
    "nflverse/nflverse-data": "Automated parquet/CSV/RDS releases of nflverse tables, including historical closing lines.",
    "nflverse/nfl4th": "Fourth-down and two-point decision model on nflfastR WP/EP (Baldwin et al.).",
    "nflverse/nflseedR": "Season and playoff Monte Carlo given team-strength / game-probability inputs.",
    "nflverse/gsisdecoder": "Utility to decode NFL GSIS player IDs. Not a prediction model.",
    "nflverse/nflplotR": "ggplot2 helpers for NFL analysis plots. Not a prediction model.",
    "nflverse/nfldata": "Companion nflverse data/code repository (actively maintained).",
    "sportsdataverse/cfbfastR": "College football PBP, EPA/PPA, and CFBD wrappers in R.",
    "CFBD/cfbd-python": "Official Python client for the CollegeFootballData API (games, PBP, lines, SP+).",
    "sportsdataverse/hoopR": "Men's basketball (NBA + NCAAB) PBP and box dumps in R.",
    "sportsdataverse/wehoop": "Women's basketball PBP client in R (out of the five-sport focus but listed for completeness).",
    "sportsdataverse/fastRhockey": "Tidy hockey PBP/box for NHL and other leagues.",
    "danmorse314/hockeyR": "NHL data package plus package xG models (hockeyR-models).",
    "lbenz730/ncaahoopR": "ESPN NCAAB play-by-play and box client (Luke Benz).",
    "swar/nba_api": "Python client for stats.nba.com endpoints (box, PBP, tracking when available).",
    "fivethirtyeight/data": "Historical 538 sports model outputs: NFL Elo, NBA RAPTOR, soccer SPI, etc. Site is defunct.",
    "josh-silverman/nfl-ats-predictor": "Leakage-safe Elo + starting-QB NFL win model, walk-forward 2019-2025, locked live 2026 ledger that trails the market.",
    "sebastianBP26/nfl_probability_engine": "Small open NFL result-forecasting engine (inspect before citing a technique).",
    "mcmacdonald/expected-goals-models": "Educational replications of hockey expected-goals models in R.",
    "maksimhorowitz/nflscrapR": "Legacy NFL PBP scraper; predecessor to nflfastR (last push 2020).",
    "ryurko/nflscrapR-data": "Legacy nflscrapR data dumps (superseded by nflverse-data).",
    "ryurko/nflscrapR-models": "Original EPA/WP model code accompanying the Yurko/Ventura/Horowitz work.",
    "ryurko/nflWAR": "Offensive WAR attempt on nflscrapR (2018). Historical methods paper companion.",
    "guga31bb/nflfastR": "Historical fork/early nflfastR (Ben Baldwin). Use nflverse/nflfastR.",
}

LEARN_FROM = [
    "nfelo",
    "cfbpicker",
    "sp-plus",
    "jp-plus",
    "the-power-rank",
    "closingline",
    "nflverse-nflfastR",
    "kenpom",
    "torvik",
    "evanmiya",
    "dunks-epm",
    "darko",
    "moneypuck",
    "evolving-hockey",
    "sam-the-model-man",
    "josh-silverman-nfl",
]


def all_entries():
    out = []
    for mod in (entries_data, entries_nfl, entries_cfb, entries_cbb_nba,
                entries_nhl_props, entries_other, entries_extra):
        out.extend(mod.entries())
    ids = [e["id"] for e in out]
    dup = [i for i, c in Counter(ids).items() if c > 1]
    if dup:
        raise SystemExit(f"duplicate ids: {dup}")
    for e in out:
        missing = [k for k in REQUIRED if k not in e]
        if missing:
            raise SystemExit(f"{e.get('id')}: missing {missing}")
    return out


def load_github():
    repos = json.loads(RAW.read_text())
    seen = set()
    out = []
    for r in repos:
        k = r["full_name"].lower()
        if k in seen:
            continue
        seen.add(k)
        r = dict(r)
        r["implements"] = IMPLEMENTS.get(r["full_name"], r.get("description") or "")
        # convert pushed_at Z to ET label for display
        r["pushed_at_et"] = fmt_gh_time(r.get("pushed_at"))
        r["updated_at_et"] = fmt_gh_time(r.get("updated_at"))
        out.append(r)
    out.sort(key=lambda x: (-(x.get("stars") or 0), x["full_name"].lower()))
    return out


def fmt_gh_time(iso):
    if not iso:
        return ""
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET)
    return dt.strftime("%Y-%m-%d %-I:%M %p ET")


def flatten(e):
    tr = e["track_record"] or {}
    metrics = tr.get("metrics") or []
    return {
        "id": e["id"],
        "name": e["name"],
        "handles": " ".join(f"@{h}" if not str(h).startswith("@") else str(h) for h in (e.get("handles") or [])),
        "url": e.get("url") or "",
        "github_url": e.get("github_url") or "none",
        "sports": "; ".join(e.get("sports") or []),
        "market_types": "; ".join(e.get("market_types") or []),
        "access": e.get("access") or "",
        "output_format": "; ".join(e.get("output_format") or []) if isinstance(e.get("output_format"), list) else (e.get("output_format") or ""),
        "methodology": e.get("methodology") or "",
        "unique_edge": e.get("unique_edge") or "",
        "track_record_summary": tr.get("summary") or "",
        "track_record_metrics": "; ".join(f"{m['label']}: {m['value']}" for m in metrics),
        "sample_size": tr.get("sample_size") or "",
        "track_record_source_url": tr.get("source_url") or "",
        "track_record_date_seen": tr.get("date_seen") or "",
        "verification": tr.get("verification") or "",
        "scrapeability": e.get("scrapeability") or "",
        "already_in_our_pipeline": "y" if e.get("already_in_our_pipeline") else "n",
        "priority_tier": e.get("priority_tier") or "",
        "category": e.get("category") or "model",
        "notes": e.get("notes") or "",
    }


def sport_counts(entries):
    c = Counter()
    for e in entries:
        if e.get("priority_tier") == "excluded" or e.get("category") == "aggregator_excluded":
            continue
        for s in e.get("sports") or []:
            c[s] += 1
    return c


def write_json_csv_xlsx(entries, repos):
    extras = {"schema_version": "1.1", "datasets": []}
    try:
        import importlib.util
        cli_path = ROOT / "catalog_cli.py"
        if cli_path.exists():
            spec = importlib.util.spec_from_file_location("catalog_cli", cli_path)
            cli = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cli)
            entries, extras = cli.merge_from_existing(entries)
    except Exception as exc:
        print("catalog_cli merge skipped:", exc)
    payload = {
        "schema_version": extras.get("schema_version") or "1.1",
        "generated": GENERATED,
        "timezone": "America/New_York",
        "notes": (
            "Model-backed sports betting / projection catalog for NBA, NFL, NHL, CFB, CBB. "
            "Track-record numbers are copied only from a cited URL on the stated date; otherwise "
            "verification is unverified or not public. Aggregator +EV screens are labeled aggregator - excluded. "
            "Self-reported vs third-party tracked is noted. Almost no Action/BetStamp/Pikkit-verified CLV was found."
        ),
        "counts": {
            "entries_total": len(entries),
            "entries_excluding_aggregators": sum(1 for e in entries if e.get("category") != "aggregator_excluded"),
            "already_in_our_pipeline": sum(1 for e in entries if e.get("already_in_our_pipeline")),
            "with_github": sum(1 for e in entries if e.get("github_url")),
            "per_sport": dict(sport_counts(entries)),
            "github_repos_listed": len(repos),
            "datasets": len(extras.get("datasets") or []),
        },
        "datasets": extras.get("datasets") or [],
        "entries": entries,
        "github_repos": repos,
    }
    (ROOT / "catalog.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    rows = [flatten(e) for e in entries]
    fields = list(rows[0].keys())
    with (ROOT / "catalog.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    repo_fields = ["full_name", "html_url", "stars", "forks", "language", "pushed_at", "pushed_at_et",
                   "updated_at", "updated_at_et", "archived", "license", "description", "implements", "topics"]
    with (ROOT / "github_repos.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=repo_fields, extrasaction="ignore")
        w.writeheader()
        for r in repos:
            row = dict(r)
            row["topics"] = "; ".join(r.get("topics") or [])
            w.writerow(row)
    try:
        import pandas as pd
        xlsx = ROOT / "catalog.xlsx"
        with pd.ExcelWriter(xlsx, engine="openpyxl") as xl:
            pd.DataFrame(rows).to_excel(xl, sheet_name="catalog", index=False)
            pd.DataFrame([{k: ("; ".join(v) if k == "topics" and isinstance(v, list) else v)
                           for k, v in r.items()} for r in repos]).to_excel(xl, sheet_name="github_repos", index=False)
            meta = [
                {"key": "generated", "value": GENERATED},
                {"key": "entries_total", "value": payload["counts"]["entries_total"]},
                {"key": "with_github", "value": payload["counts"]["with_github"]},
                {"key": "in_pipeline", "value": payload["counts"]["already_in_our_pipeline"]},
            ]
            for s, n in payload["counts"]["per_sport"].items():
                meta.append({"key": f"sport_{s}", "value": n})
            pd.DataFrame(meta).to_excel(xl, sheet_name="meta", index=False)
        return True
    except Exception as exc:
        print("xlsx failed:", exc)
        return False


TIER_ORDER = {"A": 0, "B": 1, "C": 2, "excluded": 9}


def md_escape(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def write_md(entries, repos, xlsx_ok):
    by_id = {e["id"]: e for e in entries}
    counts = sport_counts(entries)
    in_pipe = sum(1 for e in entries if e.get("already_in_our_pipeline"))
    with_gh = sum(1 for e in entries if e.get("github_url"))
    excl = [e for e in entries if e.get("category") == "aggregator_excluded"]

    lines = []
    a = lines.append
    a("# Sports betting model & props catalog")
    a("")
    a(f"_Generated {GENERATED} (America/New_York). Canonical machine-readable file: `catalog.json` (schema_version 1.1). Also: `catalog.csv`, `catalog.xlsx`, `github_repos.csv`, `INDEX.md`. Lookup / edit CLI: `python3 /workspace/model-catalog/catalog_cli.py` (see `README.md`)._")
    a("")
    a("Focus sports: **NBA, NFL, NHL, CFB, CBB**. Entries are model-backed projection or rating sources, plus the data platforms needed to build one. Cross-book +EV aggregators (OddsJam, PBA-style screens) are listed only as **aggregator - excluded** and are not in the model pipeline.")
    a("")
    a("**Record-keeping rule:** ATS, win %, ROI, and CLV figures appear only when copied from a cited URL on a stated date. Otherwise the field is `unverified` or `not public`. Self-reported ledgers are labeled separately from third-party trackers (CFBPicker / Action Network / BetStamp / Pikkit). Almost no Action / BetStamp / Pikkit-verified CLV was found for these sources. Break-even at −110 is 52.4%.")
    a("")
    a("## Snapshot")
    a("")
    a(f"- **{len(entries)}** entries total ({len(entries) - len(excl)} excluding aggregators).")
    a(f"- **In our current pipeline:** {in_pipe}. **With a GitHub repo:** {with_gh}. **GitHub repos documented:** {len(repos)}.")
    a("- **Counts by sport** (an entry can count in more than one sport; aggregators omitted): " +
      ", ".join(f"{s} {counts[s]}" for s in ["NFL", "CFB", "NBA", "CBB", "NHL"] if s in counts) + ".")
    a(f"- CFBPicker board copied {SEEN_CFBPICKER} (2026 Wk 1–16, 500 FBS games). nfelo / Sam / Prediction Engine / MoneyPuck pages copied {SEEN}. NBACapital audit {SEEN_NBA_AUDIT}.")
    a("")

    a("## Best to learn from")
    a("")
    a("Ranked by *strength of public, citable evidence* for beating a market (CLV or ATS-vs-close), then by how much the method teaches, even when the author publishes accuracy rather than a betting ledger. High self-reported ATS on a small sample ranks below a long CLV ledger. CFBPicker is a tracker, not a model — it is listed because it is the best public report card for CFB models.")
    a("")
    a("| Rank | Source | Why study it | Citable evidence (date seen) | Verification |")
    a("| ---: | --- | --- | --- | --- |")
    learn_rows = [
        ("1", "nfelo",
         "Longest public NFL CLV / ATS-vs-close ledger. Market-regressed Elo with QB and preseason win-total priors. The template for how to keep score.",
         "Header: SU 66.79%; ATS vs open 56.93%; ATS vs close 54.86%; +200.5u since 2009; mean CLV 5.84%/play; MAE 10.1. 2026 close: 54.4% (59 bets, +2.4u). 2025 close 52.4% (103 bets). 2024 close 48.1% (−9.6u). Source: https://www.nfeloapp.com/games/nfl-model-performance/ (2026-11-28).",
         "self-reported (not BetStamp/Action/Pikkit verified)"),
        ("2", "CFBPicker → SP+, JP+, The Power Rank",
         "The only uniform public CFB model report card we have (Tableau, Andrew Percival). Use it to choose which CFB ratings to study. No CLV column; market baseline Line:MCS ATS 49.2%.",
         "2026 Wk 1–16, 500 games, copied 2026-11-25 from https://public.tableau.com/app/profile/andrew.percival/viz/CFBPicker/Standings — ATS leaders: JP+ 53.1%, SP+ 52.8%, University Foot-Ball 52.5%, Power Rank 52.5%. GRD leaders: Power Rank 54.45, Action Network 54.00, Sasser 53.73, JP+ 53.53.",
         "third-party tracked (CFBPicker)"),
        ("3", "ClosingLine",
         "10k player-minutes Monte Carlo with an honest pre-tip replay: the market’s percentages were sharper than the sims. Teaches simulation design and scoring only on information known before tip. Use published *means* on NFL props, not QB rush p50s.",
         "Site claim, copied in the 2026-11-22 audit: 2025–26 NBA sims 70% SU vs market favorite 69%. No multi-year ATS-vs-close ledger.",
         "self-reported (SU, not CLV)"),
        ("4", "nflverse / nflfastR",
         "Not a betting card — the substrate almost every serious NFL model sits on (EPA/play, WP, CPOE, schedules with historical closing lines). Learn leakage-safe features and how to grade vs the close.",
         "Data/model platform; no ATS product. Repos actively pushed as of 2026-11-28 (nflfastR 559★, nflverse-data 452★).",
         "n/a (data/model platform)"),
        ("5", "KenPom, Bart Torvik, EvanMiya",
         "The CBB rating stack: tempo-free opponent-adjusted efficiency (KenPom/Torvik) and a player/lineup-driven alternative (EvanMiya). This is what to learn, even though no author ATS/CLV ledger was found.",
         "No author-published ATS/CLV on kenpom.com, barttorvik.com, or evanmiya.com as of 2026-11-28. Do not invent one from third-party team ATS blogs.",
         "not public (methods, not a betting ledger)"),
        ("6", "DARKO + Dunks & Threes EPM",
         "The two public NBA building-block impact models: Kalman / per-stat decay (DARKO) and RAPM + box/SPM prior (EPM), plus EPM’s minutes model. Inputs, not betting cards.",
         "EPM about page (audit 2026-11-22): minutes RMSE 4.6 vs 5.4 (14.5% better), 2023–24 to 2025–26 — projection error, not CLV. DARKO: no ATS/CLV ledger.",
         "self-reported projection error / not public"),
        ("7", "MoneyPuck + Evolving-Hockey",
         "Public NHL xG (GBM, AUC published, CSV dumps) and RAPM/GAR on-ice value. Learn shot-quality models and goaltending split-out. Betting CLV is not published.",
         "MoneyPuck about page 2026-11-28: 2026–27 xG AUC 0.807 vs old 0.784, trained on >289k shots (2023–24 to 2025–26). No ATS/CLV.",
         "self-reported (AUC, not betting)"),
        ("8", "Sam’s Models (lock-then-grade)",
         "Best-in-class public hygiene: EPA-style ratings locked against the first line seen, then graded in public. NFL modestly above break-even on a still-small sample; NBA honestly below. Learn the process even when the record is noise.",
         "https://samthemodelman.smmodel.workers.dev/nfl/record.html and /nba/record.html, copied 2026-11-28. NFL 73–58–5 (55.7%), 3+ edges 22–16 (57.9%). NBA 140–139–2 (50.2%), 3+ edges 45–53 (45.9%) — below 52.4% BE. Page itself says ‘still noise.’ The 2026-11-22 audit’s older NBA 104–99–2 is superseded.",
         "self-reported (locked, not third-party verified)"),
    ]
    for row in learn_rows:
        a("| " + " | ".join(md_escape(x) for x in row) + " |")
    a("")
    a("**Honorables.** Prediction Engine — public NBA 2026–27 hit-rate dashboard (37 graded days ending 2026-11-27): ML Elo ≥70% 76–19 (80.0%); points ≥65% 413–366 (53.0%); assists ≥65% 540–364 (59.7%). These are self-reported *hit rates*, not CLV, and rebounds are graded vs a model-set line. josh-silverman/nfl-ats-predictor — walk-forward 2019–2025 Elo+QB 64.3% SU vs market 66.5% (1,865 games); live 2026 66.7% vs market 71.4% at lock; log-loss favors the market. NBACapital v5 — Kalshi log-loss 0.540 vs market 0.531 on 29,172 liquid 2026–27 props (does not beat the market). David Sasser — CFBPicker ATS 52.1% / GRD 53.73 plus the best free 80% prop bands we use. Massey, ESPN FPI, inpredictable, 538 historical Elo/RAPTOR, PropSims CSV medians.")
    a("")

    a("## Modeling approaches compared")
    a("")
    a("Distinct families we actually encounter, and what each does well. A production betting model usually *combines* two or more (for example: EPA ratings + market regression + a minutes sim).")
    a("")
    a("| Family | Typical inputs | What it does well | Weaknesses / watch-outs | Examples in this catalog |")
    a("| --- | --- | --- | --- | --- |")
    a("| **Elo / Bradley-Terry / logistic strength** | Game results, sometimes margin and QB/starting lineup; often a preseason prior | Simple, stable team ratings; easy to walk forward; good SU / win-probability baseline | Trails a sharp close unless you regress toward the market; slow to absorb injuries unless you add a QB term | nfelo, DRatings, Prediction Engine ML Elo, josh-silverman, 538 Elo, Sagarin |")
    a("| **Market-regressed / market-derived ratings** | Opens, closes, win totals, or implied team strength from the board | Best CLV hygiene; nfelo’s public ATS-vs-close is the demonstration | Easy to confuse ‘close to the close’ with an edge; FPI often *is* the market | nfelo, inpredictable, ESPN FPI as a prior |")
    a("| **Massey least squares / global linear ratings** | Score margins, home, opponent | Textbook linear-algebra rating; one system explains the whole season | Can be pulled by blowouts unless down-weighted; 2026 CFBPicker Massey ATS 48.9% | Massey, Sagarin points variants |")
    a("| **Tempo-free possession efficiency** | Points per possession, opponent adjustment, tempo, garbage-time filters | The right unit of analysis in basketball and CFB; best public CBB/CFB ratings live here | Team black boxes lag transfers and lineup shocks; no automatic prop layer | KenPom, Torvik, SP+, FEI |")
    a("| **Player- or lineup-driven team ratings** | RAPM / on-off, minutes, transfers, lineups | Updates faster when a star is out or a transfer lands; natural bridge to props | Noisier; needs a strong prior (box/SPM) and a minutes model | EvanMiya, EPM, DARKO, LEBRON, RAPTOR |")
    a("| **EPA on play-by-play** | nflfastR / cfbfastR PBP, situation, opponent | Best open football feature set (EPA/play, CPOE, success rate); natural opponent adjustment | Raw EPA is not a spread; must add injuries, weather, market anchors | nflfastR, Sam’s Models, nflscrapR-models (legacy) |")
    a("| **RAPM + box prior (plus-minus)** | On/off stints, box-score SPM prior, luck adjustment | Modern NBA (and hockey GAR) impact: isolates player value from teammates | Not a betting line by itself; needs minutes, opponent, and a conversion to points | EPM, LEBRON, Evolving-Hockey GAR |")
    a("| **Kalman / Bayesian per-stat decay** | Game-by-game box (and tracking) skill components | Principled updating and uncertainty; skill-component props (usage, rebound rate) | Official DARKO code is not on a public GitHub we found (APanalytics/DARKO 404) | DARKO |")
    a("| **Monte Carlo player-minutes sims** | Player ratings × projected minutes, injury report, last-year priors early | Joint props (correlations, TD, combo markets); honest pre-tip replay is possible | Garbage in (minutes / injury) = garbage out; p50 ≠ mean (ClosingLine QB rush lesson) | ClosingLine, PropSims, Dimers, nflseedR, SportsLine |")
    a("| **GBM / XGBoost (xG and props)** | Shots (location, angle, type) or box/rate features for props | State of the art for NHL shot quality (MoneyPuck AUC 0.807) and many prop means | Hit rate ≠ EV; must still convert a mean to a market probability and beat the close | MoneyPuck, Prediction Engine props, open xG repos |")
    a("| **Poisson / negative binomial counts** | Usage, rate, opponent defense, minutes | Natural model for goals, TDs, receptions, threes | Overdispersion and correlation across teammates need care | Often sitting under prop sims (ATD = 1−exp(−xTD) is the Poisson special case) |")
    a("| **In-game / live WP** | Score, time, timeouts, pregame spread | Decision quality (4th down) and live betting calibration | A great WP model can still have no sides CLV | nfl4th, inpredictable, Prediction Engine live checkpoints |")
    a("| **Cross-book +EV screens** | Many books’ prices, hold, limits | Line shopping and CLV *measurement* | **Not a model.** Excluded from the pipeline (OddsJam, PBA-style) | OddsJam, PBA-style (excluded) |")
    a("")
    a("**Practical takeaway.** If the goal is *beating the close*, start with nflverse (features + historical closes) or CFBD (CFB lines), grade walk-forward against the close, and study nfelo’s published CLV ledger for the scorekeeping standard. If the goal is *building a better rating*, study KenPom/SP+ (possessions), EPM/DARKO (player impact), and MoneyPuck (xG). If the goal is *props*, start from minutes + usage + a distribution (ClosingLine / PropSims / Sasser bands), never from an aggregator EV screen.")
    a("")

    # sport sections
    sport_order = ["NFL", "CFB", "NBA", "CBB", "NHL"]
    a("## Entries by sport")
    a("")
    a("Multi-sport sources appear under every sport they cover. Full write-ups are not repeated here — see **Full entries** below, once per source.")
    a("")

    def sort_key(e):
        return (TIER_ORDER.get(e.get("priority_tier") or "C", 5), e["name"].lower())

    def write_sport(sport):
        group = [e for e in entries if sport in (e.get("sports") or []) and e.get("category") != "aggregator_excluded"]
        group.sort(key=sort_key)
        a(f"### {sport} ({len(group)})")
        a("")
        a("| Name | Tier | Pipeline | GitHub | Markets | Track record (short) | Verification |")
        a("| --- | --- | --- | --- | --- | --- | --- |")
        for e in group:
            tr = e["track_record"]
            mets = tr.get("metrics") or []
            short = "; ".join(f"{m['label']}: {m['value']}" for m in mets) if mets else (tr.get("summary") or "")[:140]
            a("| " + " | ".join([
                f"**{md_escape(e['name'])}**",
                e.get("priority_tier") or "",
                "y" if e.get("already_in_our_pipeline") else "n",
                "yes" if e.get("github_url") else "none",
                md_escape(", ".join(e.get("market_types") or [])),
                md_escape(short),
                md_escape(tr.get("verification") or ""),
            ]) + " |")
        a("")

    def write_entry(e):
        handles = ", ".join(f"@{h}" for h in (e.get("handles") or [])) or "—"
        url = e.get("url") or "—"
        gh = e.get("github_url") or "none"
        tr = e["track_record"]
        a(f"#### {e['name']}")
        a("")
        a(f"- **ID:** `{e['id']}` · **Handles:** {handles} · **Priority:** {e.get('priority_tier')} · **Category:** {e.get('category') or 'model'}")
        a(f"- **URL:** {url}")
        a(f"- **GitHub:** {gh}")
        a(f"- **Sports:** {', '.join(e.get('sports') or [])} · **Markets:** {', '.join(e.get('market_types') or []) or '—'}")
        a(f"- **Access:** {e.get('access')} · **Output:** {', '.join(e.get('output_format') or []) if isinstance(e.get('output_format'), list) else e.get('output_format')}")
        a(f"- **Already in our pipeline:** {'yes' if e.get('already_in_our_pipeline') else 'no'} · **Scrapeability:** {e.get('scrapeability')}")
        a(f"- **Methodology:** {e.get('methodology')}")
        a(f"- **Unique edge / what to learn:** {e.get('unique_edge')}")
        src = tr.get("source_url") or "—"
        a(f"- **Track record** ({tr.get('verification')}; seen {tr.get('date_seen')}; source: {src}): {tr.get('summary')}")
        if tr.get("sample_size"):
            a(f"- **Sample size:** {tr['sample_size']}")
        if e.get("notes"):
            a(f"- **Notes:** {e['notes']}")
        a("")

    for s in sport_order:
        write_sport(s)

    a("## Full entries")
    a("")
    a("One write-up per source, ordered by priority tier then name. Aggregators are at the end.")
    a("")
    unique = [e for e in entries if e.get("category") != "aggregator_excluded"]
    unique.sort(key=sort_key)
    for e in unique:
        write_entry(e)

    a("### Aggregators — excluded")
    a("")
    a("These are listed so they are not mistaken for models. They are **not** in the pipeline.")
    a("")
    for e in excl:
        write_entry(e)

    # github
    a("## GitHub repositories")
    a("")
    a(f"Metadata pulled from the GitHub API on 2026-11-28. `pushed_at` is converted from UTC to America/New_York. {len(repos)} unique repos.")
    a("")
    a("| Repo | Stars | Last push (ET) | Language | What it implements |")
    a("| --- | ---: | --- | --- | --- |")
    for r in repos:
        a("| " + " | ".join([
            f"[{r['full_name']}]({r['html_url']})",
            str(r.get("stars") if r.get("stars") is not None else ""),
            md_escape(r.get("pushed_at_et") or r.get("pushed_at") or ""),
            md_escape(r.get("language") or "—"),
            md_escape(r.get("implements") or r.get("description") or ""),
        ]) + " |")
    a("")
    a("Notable 404s from this pass (do not invent URLs): `nickwan/nfelo` (nfelo has no official public repo we found), `APanalytics/DARKO`, `CollegeFootballData/cfbd-python` (correct org is `CFBD`), `danmorsecode/hockeyR` (correct is `danmorse314/hockeyR`). No official MoneyPuck GitHub found.")
    a("")

    a("## Gaps and unverifiable items")
    a("")
    a("- **Almost no third-party betting-tracker verification.** Action Network / BetStamp / Pikkit-verified CLV for these modelers was not found. nfelo, Sam, Prediction Engine, and ClosingLine ledgers are self-reported (Sam at least locks the line first). CFBPicker is the main third-party *model* tracker, and it has no CLV column.")
    a("- **KenPom, Torvik, EvanMiya, DARKO, EPM, MoneyPuck, Evolving-Hockey** publish excellent methods and (in some cases) projection error or AUC, but not a betting ATS/CLV ledger we could copy. Do not back-solve a fake ATS from blog tables.")
    a("- **Jake Venom, OddsTrader, Room44, WhizardData, Props Made Easy, xEP, MySpariEdge, Football Gold, Waldman, AlphaSI, hedging_henry, and leftover BetBoltWatch handles** have no citable ledger in this pass. Treat as watch-list only.")
    a("- **Prediction Engine** NFL performance URL 404 on 2026-11-28. NBA hit rates include a high-confidence ML tier (not a flat ATS) and a rebounds line that is not a market price.")
    a("- **Armchair Logan** public record starts Week 8 2026 per the operator; figures were not recaptured on 2026-11-28.")
    a("- **ClosingLine** 70/69 is SU accuracy vs the favorite, not ATS or CLV, and is one NBA season.")
    a("- **FiveThirtyEight** live forecasts are gone; only historical CSVs remain. Accuracy claims were not re-audited from archives.")
    a("- **NHL betting records are thin.** MoneyPuck AUC is not a sides CLV. DRatings/Dimers/SportsLine hockey cards were not independently graded here.")
    a("- **CFBPicker screenshots** cover 2026 Wk 1–16 as of 2026-11-25 (dashboard last published Nov 19, 2026). ATS percentages will move. Some BetBoltWatch members may have CFBPicker rows we did not isolate on the crop.")
    a("- **NBACapital** failed its own market test (log-loss 0.540 vs 0.531). The 2026-11-22 audit’s older Sam NBA 104–99–2 figure is superseded by the 2026-11-28 live page (140–139–2).")
    a("- **SportsLine, Warren Sharp, and some TeamRankings / Dimers pages** are paywalled; only the CFBPicker SportsLine row was copied.")
    a("- Pipeline GitHub for nfl-models itself was previously left local and is not treated as a public methods repo.")
    a("")
    a("## Source notes")
    a("")
    a("- Started from `/workspace/nfl-models` (README, WORKFLOW, fetchers), `/workspace/nov22`, `/workspace/nov25`, `/workspace/nov26`, `/workspace/NBACapital_audit_handoff.md`, `/workspace/sports-model-handoff`, CFBPicker screenshots under `/workspace/pdawg-thread/` and `/workspace/pdawg-cfbpicker.png`, and the BetBoltWatch X list `2117257666732884322` (31 members, fetched 2026-11-28).")
    a("- No posts were made to X. No bets were placed.")
    a("")
    (ROOT / "CATALOG.md").write_text("\n".join(lines) + "\n")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    entries = all_entries()
    repos = load_github()
    xlsx_ok = write_json_csv_xlsx(entries, repos)
    write_md(entries, repos, xlsx_ok)
    try:
        import importlib.util
        cli_path = ROOT / "catalog_cli.py"
        if cli_path.exists():
            spec = importlib.util.spec_from_file_location("catalog_cli", cli_path)
            cli = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cli)
            cli.sync_after_emit()
    except Exception as exc:
        print("catalog_cli index sync skipped:", exc)
    counts = sport_counts(entries)
    print("generated", GENERATED)
    print("entries", len(entries))
    print("per_sport", dict(counts))
    print("in_pipeline", sum(1 for e in entries if e.get("already_in_our_pipeline")))
    print("with_github", sum(1 for e in entries if e.get("github_url")))
    print("repos", len(repos))
    print("xlsx", xlsx_ok)
    for p in ["catalog.json", "catalog.csv", "catalog.xlsx", "CATALOG.md", "github_repos.csv"]:
        fp = ROOT / p
        print(p, "OK" if fp.exists() else "MISSING", fp.stat().st_size if fp.exists() else 0)


if __name__ == "__main__":
    main()
