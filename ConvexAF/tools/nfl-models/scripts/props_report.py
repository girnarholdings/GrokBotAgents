#!/usr/bin/env python3
from __future__ import annotations
import json, math
from dataclasses import fields
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from nfl_models.schema import PlayerProp, SourceResult
from nfl_models.consensus import prop_consensus, implied
from nfl_models.fetchers import sasser, closingline, espn_proj
from nfl_models.fetchers.util import now_iso

ROOT = Path("/workspace/nfl-models")
DATE = "2026-11-26"
GAMES = {"CHI@DET", "PHI@DAL", "KC@BUF"}
ET = ZoneInfo("America/New_York")
KICK = {"CHI@DET": "1:00 PM ET", "PHI@DAL": "4:30 PM ET", "KC@BUF": "8:20 PM ET"}
MKT_LABEL = {
    "pass_yds": "pass yds", "rush_yds": "rush yds", "rec_yds": "rec yds",
    "receptions": "receptions", "pass_att": "pass att", "pass_cmp": "completions",
    "pass_td": "pass TDs", "pass_int": "INTs", "rush_att": "rush att",
    "kick_pts": "kicker pts", "rush_rec_yds": "rush+rec yds", "long_rush": "longest rush",
    "atd": "anytime TD", "first_td": "first TD", "last_td": "last TD", "two_td": "2+ TDs",
}

def et_now():
    return datetime.now(ET)

def et_label(iso):
    if not iso:
        return "?"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            from datetime import timezone
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(ET).strftime("%-I:%M %p ET")
    except Exception:
        return iso

def prop_from_dict(d):
    allowed = {f.name for f in fields(PlayerProp)}
    return PlayerProp(**{k: v for k, v in d.items() if k in allowed})

def result_from_run(src):
    return SourceResult(
        source=src.get("source") or "", ok=bool(src.get("ok")),
        mode=src.get("mode") or "scrape", fetched_at=src.get("fetched_at") or now_iso(),
        props=[prop_from_dict(p) for p in (src.get("props") or [])],
        error=src.get("error"), notes=src.get("notes") or "",
    )

def american_to_dec(o):
    o = int(o)
    return 1 + o / 100 if o > 0 else 1 + 100 / abs(o)

def dec_to_american(d):
    profit = d - 1
    return int(round(profit * 100)) if profit >= 1 else int(round(-100 / profit))

def combined_odds(odds):
    d = 1.0
    for o in odds:
        d *= american_to_dec(o)
    return dec_to_american(d)

def break_even(american):
    return 100 / (american + 100) if american > 0 else abs(american) / (abs(american) + 100)

def fmt_odds(o):
    if o is None:
        return "—"
    o = int(o)
    return f"+{o}" if o > 0 else str(o)

def fmt_p(p):
    return "—" if p is None else f"{p*100:.0f}%"

def side_of(row):
    mkt = row["market"]
    n_models = row.get("n_models") or 0
    if mkt in ("atd", "first_td", "last_td", "two_td"):
        return "yes", row.get("avg_p_yes"), row.get("over_odds"), n_models, n_models
    n_over = row.get("n_over") or 0
    n_under = row.get("n_under") or 0
    if n_over > n_under:
        return "over", row.get("avg_p_over"), row.get("over_odds"), n_over, n_models
    if n_under > n_over:
        pu = (1 - row["avg_p_over"]) if row.get("avg_p_over") is not None else None
        return "under", pu, row.get("under_odds"), n_under, n_models
    eo, eu = row.get("edge_over"), row.get("edge_under")
    if (eo or -99) >= (eu or -99):
        return "over", row.get("avg_p_over"), row.get("over_odds"), n_over, n_models
    pu = (1 - row["avg_p_over"]) if row.get("avg_p_over") is not None else None
    return "under", pu, row.get("under_odds"), n_under, n_models

def model_vals(row):
    bits = []
    for m in row.get("models") or []:
        src = (m.get("source") or "").replace("x:", "").replace("espn_proj", "ESPN")
        src = src.replace("fantasypros", "FP").replace("propsims", "PropSims")
        src = src.replace("sasser", "Sasser").replace("closingline", "CL")
        if m.get("projection") is not None:
            v = m["projection"]
            bits.append(f"{src} {v:.1f}" if isinstance(v, float) else f"{src} {v}")
        elif m.get("prob") is not None:
            bits.append(f"{src} {m['prob']*100:.0f}%")
    return "; ".join(bits)

def score_row(row):
    side, mp, price, n_side, n_models = side_of(row)
    if n_models < 2 or price is None:
        return -99
    if row["market"] in ("atd", "first_td") and row.get("avg_p_yes") is None:
        return -99
    agree = n_side / max(n_models, 1)
    if side == "over":
        edge = row.get("edge_over") or 0
    elif side == "under":
        edge = row.get("edge_under") or 0
    else:
        edge = (mp - implied(price)) if mp is not None and implied(price) else 0
    return agree * 4 + edge * 8 + min(n_models, 6) * 0.15 + (0.2 if n_side >= 4 else 0)

def main():
    cache = ROOT / "runs" / DATE / "cache"
    current = json.loads((ROOT / "runs" / DATE / "run.json").read_text())
    results = []
    print("fetch sasser (cache)...")
    r = sasser.fetch(DATE, cache_dir=cache)
    print(" ", r.ok, len(r.props), r.error)
    results.append(r)
    print("fetch closingline (cache)...")
    r = closingline.fetch(DATE, cache_dir=cache)
    print(" ", r.ok, len(r.props), r.error)
    results.append(r)
    print("fetch espn_proj...")
    r = espn_proj.fetch(DATE, cache_dir=cache)
    print(" ", r.ok, len(r.props), r.error)
    if not r.ok:
        raw = json.loads(Path("/workspace/nov26/espn_proj.json").read_text())
        props, ts = [], now_iso()
        for pl in raw:
            mapped = {k: pl[k] for k in (
                "pass_att","pass_cmp","pass_yds","pass_td","pass_int",
                "rush_att","rush_yds","receptions","rec_yds"
            ) if pl.get(k) is not None}
            if pl.get("raw"):
                st = {int(k): v for k, v in pl["raw"].items() if str(k).isdigit()}
                fg, xp = st.get(80), st.get(86)
                if fg is not None or xp is not None:
                    mapped["kick_pts"] = 3 * float(fg or 0) + float(xp or 0)
            for mkt, val in mapped.items():
                props.append(PlayerProp(source="espn_proj", fetched_at=ts, game_id="",
                    player=pl["name"], team=pl.get("team") or "", market=mkt,
                    projection=float(val), notes="ESPN week 12 fallback file"))
            xtd = (pl.get("rush_td") or 0) + (pl.get("rec_td") or 0)
            if xtd:
                props.append(PlayerProp(source="espn_proj", fetched_at=ts, game_id="",
                    player=pl["name"], team=pl.get("team") or "", market="atd",
                    projection=float(xtd), prob=1-math.exp(-float(xtd)),
                    notes="P(ATD) from ESPN rush+rec TD"))
        r = SourceResult("espn_proj", bool(props), "api", ts, props=props, notes=f"fallback file, {len(props)} rows")
        print("  fallback", len(props))
    results.append(r)

    keep = {"rotowire_dk", "fantasypros", "propsims", "x_manual"}
    probes = {"xep_site","whizarddata","myspariedge_site","propsmadeeasy","numberfire",
              "fourfor4","fantasylabs","fanduel_research","propabilitybets","prediction_eng",
              "footballgold","waldman","alphasi"}
    for src in current.get("sources") or []:
        if src.get("source") in keep or src.get("source") in probes:
            results.append(result_from_run(src))

    markets = {
        "CHI@DET": {"home": "DET", "away": "CHI"},
        "PHI@DAL": {"home": "DAL", "away": "PHI"},
        "KC@BUF": {"home": "BUF", "away": "KC"},
    }
    props = prop_consensus(results, markets)
    tg = [p for p in props if p.get("game_id") in GAMES]
    print("thanksgiving consensus rows", len(tg))

    status = []
    seen = set()
    for r in results:
        if r.source in seen:
            continue
        seen.add(r.source)
        status.append({"source": r.source, "ok": r.ok, "n_props": len(r.props),
                       "fetched_at": r.fetched_at, "error": r.error, "notes": r.notes})

    ranked = []
    for row in tg:
        if row["market"] == "last_td":
            continue
        side, mp, price, n_side, n_models = side_of(row)
        row = dict(row)
        row["_score"] = score_row(row)
        row["_side"], row["_mp"], row["_price"], row["_n_side"] = side, mp, price, n_side
        ranked.append(row)
    ranked.sort(key=lambda r: r["_score"], reverse=True)

    outdir = ROOT / "runs" / DATE
    (outdir / "props_run.json").write_text(json.dumps({
        "generated_at": et_now().isoformat(),
        "prices_source": "DraftKings via RotoWire",
        "sources": status, "ranked": ranked[:60],
    }, indent=2, default=str))

    table = []
    for row in ranked:
        if row["_price"] is None:
            continue
        if row["market"] not in ("atd", "first_td") and (row.get("n_over") or 0) + (row.get("n_under") or 0) < 2:
            continue
        if row["market"] in ("atd", "first_td") and row.get("avg_p_yes") is None:
            continue
        table.append(row)
        if len(table) >= 25:
            break

    dk_ts = next((r.fetched_at for r in results if r.source == "rotowire_dk"), None)
    xprops = [p for r in results if r.source == "x_manual" for p in r.props]
    bysrc = {s["source"]: s for s in status}
    md = []
    md.append("# Thanksgiving props — expanded model board")
    md.append("")
    md.append(
        f"Generated **{et_now().strftime('%-I:%M %p ET')}** (America/New_York). "
        f"DK prices via RotoWire as of **{et_label(dk_ts)}**. "
        "CHI@DET is still scheduled for 1:00 PM ET — those legs may be close to lock; "
        "4:30 and 8:20 parlays are preferred."
    )
    md.append("")
    md.append("Not betting advice. No bets placed. Not posted to X. Model-backed only; aggregator EV sites were not used.")
    md.append("")
    md.append("## Source status (every props source attempted today)")
    md.append("")
    md.append("| Source | Data for today? | Details |")
    md.append("|---|---|---|")
    HUMAN = [
        ("sasser", "Sasser (davidsasser.com, all markets)"),
        ("closingline", "ClosingLine (all players)"),
        ("armchair_logan", "Armchair Logan /api/state"),
        ("espn_proj", "ESPN weekly fantasy projections"),
        ("fantasypros", "FantasyPros consensus projections (public top-10/position)"),
        ("propsims", "PropSims 10k-sim medians (CSV)"),
        ("x:xEP", "xEP (site + X)"),
        ("x:dfskitchen", "dfskitchen first-TD sims (X)"),
        ("x_manual", "X ingest rollup"),
        ("rotowire_dk", "DraftKings player props via RotoWire (prices, not a model)"),
        ("xep_site", "xEP site (xep.ai/nflplayerprops)"),
        ("whizarddata", "WhizardData"),
        ("myspariedge_site", "MySpariEdge site (ATD + trend boards)"),
        ("x:MySpariEdge", "MySpariEdge on X"),
        ("propsmadeeasy", "Props Made Easy"),
        ("numberfire", "numberFire"),
        ("fourfor4", "4for4 projections"),
        ("fantasylabs", "FantasyLabs"),
        ("fanduel_research", "FanDuel Research"),
        ("propabilitybets", "PropabilityBets"),
        ("prediction_eng", "Prediction_Eng / predictionengine.io"),
        ("footballgold", "Football Gold"),
        ("waldman", "Waldman"),
        ("alphasi", "AlphaSI"),
    ]
    for key, label in HUMAN:
        if key == "armchair_logan":
            md.append("| Armchair Logan /api/state | **No** player props (game consensus only) | `/api/state` has 0 player keys |")
            continue
        if key.startswith("x:") and key not in bysrc:
            src_name = key.split(":", 1)[1]
            n = len([p for p in xprops if src_name.lower() in (p.source or "").lower()])
            if n:
                md.append(f"| {label} | **Yes** — {n} rows via X ingest | See x_manual |")
            elif key == "x:MySpariEdge":
                md.append("| MySpariEdge on X | Partial — game/trend posts, no full ATD board | DET +1.5 66.1%, PHI +9.5 67.5%, Bills ML 56.7%; trends Odunze 25+ rec 10/10, Swift 40+ rush 9/10, Gibbs 20+ rush att 8/10 |")
            else:
                md.append(f"| {label} | **No numeric board today** | — |")
            continue
        s = bysrc.get(key)
        if not s:
            md.append(f"| {label} | Not in this run | — |")
            continue
        if s["ok"] and s["n_props"] > 0:
            md.append(f"| {label} | **Yes** — {s['n_props']} rows at {et_label(s['fetched_at'])} | {(s['notes'] or '')[:180]} |")
        else:
            md.append(f"| {label} | **No** | {(s['error'] or s['notes'] or '')[:220]} |")

    md.append("")
    md.append("### Notes on sources")
    md.append("- PropSims **medians** from the public CSV are the numbers used here. One-sim “typical box” tweets (Caleb 353, Odunze 133, Goff 287) are a single path, not the median, and were not used as projections.")
    md.append("- PropSims Thanksgiving article leans (~50–52% “chance”) sometimes disagree with the same day’s CSV medians (Allen pass, Cook rush, Goff pass). **CSV medians win.**")
    md.append("- FantasyPros public pages only embed the top 10 at each position, so Mahomes, Saquon, Worthy, Shakir, Odunze and others are missing from FP.")
    md.append("- xEP’s public site is 404/paywalled. The usable number is the X post: Saquon 76.4 vs 64.5. An xEP image circulating today was a Fanatics/DK 5-leg SGP graphic, not model projections, and was discarded.")
    md.append("- Longest reception and 2+ TD were in the RotoWire schema but **no DraftKings prices** were populated for these three games.")
    md.append("")
    md.append("## Top 25 props (three-game board)")
    md.append("")
    md.append("| # | Game | Prop | DK price | Models (side) | Proj / P(side) | L10 hit (Sasser O) | Edge vs implied |")
    md.append("|---|---|---|---|---|---|---|---|")
    for i, row in enumerate(table, 1):
        side, mp, price, n_side, n_models = row["_side"], row["_mp"], row["_price"], row["_n_side"], row.get("n_models") or 0
        if row["market"] in ("atd", "first_td"):
            count = f"{n_models} model{'s' if n_models!=1 else ''}"
        else:
            count = f"{n_side} of {n_models} {side}"
        hit = row.get("hit_rate") or "—"
        if side == "over":
            edge = row.get("edge_over")
        elif side == "under":
            edge = row.get("edge_under")
        else:
            edge = (mp - implied(price)) if mp is not None and implied(price) else None
        edge_s = f"{edge*100:+.1f} pp" if edge is not None else "—"
        label = f"{row['player']} {side.upper() if side!='yes' else 'YES'} {row['line'] if row.get('line') is not None else ''} {MKT_LABEL.get(row['market'], row['market'])}".replace("  ", " ")
        md.append(
            f"| {i} | {row['game_id']} {KICK.get(row['game_id'],'')} | {label} | {fmt_odds(price)} | {count} | "
            f"{fmt_p(mp)}; {model_vals(row)[:200]} | {hit} | {edge_s} |"
        )
    md.append("")
    md.append("Hit rate is Sasser’s published overs vs the current line (L10 or whatever sample they list), not a generic last-10. A low over-hit supports the under.")
    md.append("")

    def find(game, player_sub, market):
        player_sub = player_sub.lower()
        for row in ranked:
            if row["game_id"] != game:
                continue
            if player_sub not in (row["player"] or "").lower():
                continue
            if row["market"] != market:
                continue
            if row["_price"] is not None:
                return row
        return None

    def leg_txt(row):
        side = row["_side"]
        m = MKT_LABEL.get(row["market"], row["market"])
        if row["market"] in ("atd", "first_td"):
            prop = f"{row['player']} {m}"
        else:
            prop = f"{row['player']} {side.upper()} {row.get('line')} {m}"
        return (f"{row['game_id']} {prop} at {fmt_odds(row['_price'])} "
                f"({row.get('_n_side')} of {row.get('n_models')} {side if side!='yes' else 'models'}; model P={fmt_p(row['_mp'])})")

    legs = {
        "allen_u_rush": find("KC@BUF", "josh allen", "rush_yds"),
        "allen_o_pass": find("KC@BUF", "josh allen", "pass_yds"),
        "mahomes_o_pass": find("KC@BUF", "mahomes", "pass_yds"),
        "shakir_o": find("KC@BUF", "shakir", "rec_yds"),
        "worthy_o": find("KC@BUF", "worthy", "rec_yds"),
        "dak_u_ptd": find("PHI@DAL", "prescott", "pass_td"),
        "goedert": find("PHI@DAL", "goedert", "receptions"),
        "devonta": find("PHI@DAL", "devonta", "receptions") or find("PHI@DAL", "smith", "receptions"),
        "lemon": find("PHI@DAL", "lemon", "rec_yds"),
        "javonte_rec": find("PHI@DAL", "javonte", "rec_yds"),
        "javonte_ftd": find("PHI@DAL", "javonte", "first_td"),
        "lamb_ftd": find("PHI@DAL", "lamb", "first_td"),
        "arsb_u_rec": find("CHI@DET", "st. brown", "receptions"),
        "goff_att": find("CHI@DET", "goff", "pass_att"),
        "emmett": find("KC@BUF", "emmett", "rush_yds"),
        "milton_rush": find("PHI@DAL", "milton", "rush_yds"),
    }
    # correct sides if find() returned the majority side (should already)
    notes = {
        "A": ("A. Allen rush under + Goedert receptions over (cross-game)",
              ["allen_u_rush", "goedert"],
              "Allen rush under is 5-of-5 after using ClosingLine’s rush mean (25.6), not the unusable p50 of 7. Goedert over 3.5 receptions is 4-of-4 including PropSims median 4.0 — cleaner than his rec-yards market, where PropSims median 30 sits under the 32.5 line."),
        "B": ("B. Shakir rec over + DeVonta receptions under (cross-game)",
              ["shakir_o", "devonta"],
              "Shakir 4-of-4 over 37.5. DeVonta under 5.5 receptions is 4-of-4 (Sasser/CL/PropSims ~4.0–4.1; ESPN 5.45 is closest to the line)."),
        "C": ("C. Allen pass over + Makai Lemon rec over (cross-game)",
              ["allen_o_pass", "lemon"],
              "Allen 5-of-5 over 217.5 pass yards (Sasser L10 overs 7/10). Lemon 4-of-4 over 29.5 rec yards; less famous, but the model stack agrees."),
        "D": ("D. Mahomes pass over + DeVonta receptions under (cross-game)",
              ["mahomes_o_pass", "devonta"],
              "Mahomes over 235.5 is 4-of-4; PropSims median 237 is only a yard and a half over, so this is not a smash by itself. DeVonta under 5.5 receptions is the stronger second leg."),
        "E": ("E. Allen rush under + Shakir over + Goedert receptions over",
              ["allen_u_rush", "shakir_o", "goedert"],
              "Two 8:20 legs plus one 4:30 leg. Allen rush + Shakir are the cleaner pair; Goedert receptions (not yards) is the third."),
        "F": ("F. Allen rush under + Lemon rec over + Javonte rec yards over",
              ["allen_u_rush", "lemon", "javonte_rec"],
              "Cross-game 3-leg. Javonte over 7.5 rec yards is 5-of-5 (Sasser 15.9, others 11–13). Not his rushing market, which is split."),
        "G": ("G. Longshot: Javonte first TD + Shakir over (cross-game)",
              ["javonte_ftd", "shakir_o"],
              "dfskitchen 10k-sim first-TD rate for Javonte was 13.6% (break-even at +400 is 20%). Props Made Easy flagged Javonte as a first-TD value on X without a published probability. Longshot, not a consensus edge."),
        "H": ("H. Longshot: Lamb first TD + Allen rush under (cross-game)",
              ["lamb_ftd", "allen_u_rush"],
              "dfskitchen first-TD: Lamb 20.3% (highest in PHI@DAL). Paired with the cleanest 8:20 under. First-TD markets are noisy and juiced."),
        "I": ("I. (1PM risk) St. Brown under receptions + Allen rush under",
              ["arsb_u_rec", "allen_u_rush"],
              "Amon-Ra under 7.5 receptions: PropSims median 6.0, CL 6.3, ESPN 6.7 (FP 7.0 was on an earlier public board; not in this consensus row). Skip if CHI@DET is down or near lock."),
    }

    def parlay(keys):
        rows = []
        for k in keys:
            if not legs.get(k):
                return None
            rows.append(legs[k])
        odds = [int(r["_price"]) for r in rows]
        comb = combined_odds(odds)
        ps = [r["_mp"] for r in rows if r["_mp"] is not None]
        hit = math.prod(ps) if len(ps) == len(rows) else None
        games = {r["game_id"] for r in rows}
        sgp = ("cross-game" if len(games) == len(rows)
               else f"INCLUDES SAME-GAME legs — book may reprice")
        return {"rows": rows, "combined": comb, "be": break_even(comb), "hit": hit, "sgp": sgp}

    md.append("## Parlays (6–8 slips)")
    md.append("")
    md.append("Prices below are **independent products of the listed DK legs**, not a DraftKings SGP ticket. Same-game parlays will be shortened. Target window +250 to +500 before any SGP reprice. Rough hit chance is the product of model-average probabilities and **assumes independence** (too high if legs share a game script).")
    md.append("")
    shown = 0
    for key in ["A","B","C","D","E","F","G","H","I"]:
        name, ks, note = notes[key]
        sl = parlay(ks)
        if not sl:
            missing = [k for k in ks if not legs.get(k)]
            md.append(f"<!-- skipped {name}: missing {missing} -->")
            continue
        shown += 1
        md.append(f"### {shown}. {name}")
        md.append("")
        for r in sl["rows"]:
            md.append(f"- {leg_txt(r)}")
        hit_s = f"{sl['hit']*100:.1f}%" if sl["hit"] is not None else "n/a (missing model P on a leg)"
        md.append(f"- **Combined (independent): {fmt_odds(sl['combined'])}** · break-even {sl['be']*100:.1f}% · rough hit chance {hit_s}")
        md.append(f"- {sl['sgp']}")
        md.append(f"- {note}")
        md.append("")
        if shown >= 8:
            break

    md.append("## 1:00 PM (CHI@DET) caveats")
    md.append("")
    md.append("- Confirmed inactives (late morning): CHI Gordon/Yiadom/Hicks/Roschon/McFadden/Loving/Keenum; DET Clark, Wonnum, Wheat, Rakestraw, Abney. Hutchinson and Jack Campbell already out. Most models were posted pre-inactives.")
    md.append("- Goff **passing yards** is no longer a clean under: Sasser and ClosingLine sit under 281.5, ESPN also under, but FantasyPros 287.2 and PropSims median **293** are overs. Do not pound Goff U281.5 the way the 12:27 PM ET slips did.")
    md.append("- Gibbs rush is also split (Sasser/CL under vs ESPN/FP/PropSims over or near the number).")
    md.append("")
    md.append("## Method")
    md.append("")
    md.append("- P(over) uses Sasser’s 80% band when present (sd = (upper−lower)/2.563); otherwise heuristic SDs (pass 45, rush 28, rec 24, receptions 1.6, pass att 4, pass TD 0.9, kick pts 3).")
    md.append("- ATD probabilities: source-published P when available (ClosingLine); otherwise 1−exp(−expected TDs) from ESPN/FP/PropSims. First TD: dfskitchen sim shares only where published.")
    md.append("- Implied probabilities are vig-inclusive. Edge is model-average P minus implied.")
    md.append("- ClosingLine projections use the published mean (pass_yds / rush_yds / rec_yds). QB rush p50s (Allen 7, Milton 7) were discarded as unusable point estimates.")
    md.append("")

    text = "\n".join(md)
    (outdir / "PROPS.md").write_text(text)
    (outdir / "SLIPS_PROPS.md").write_text(text)
    Path("/workspace/nov26/PROPS.md").write_text(text)
    print("wrote", outdir / "PROPS.md")
    print("top table", len(table), "slips", shown)
    for i, row in enumerate(table, 1):
        print(f"{i:2} {row['game_id']} {row['player']} {row['_side']} {row.get('line')} {row['market']} {fmt_odds(row['_price'])} {row['_n_side']}/{row.get('n_models')} P={fmt_p(row['_mp'])} hit={row.get('hit_rate')} score={row['_score']:.2f}")
    print("--- parlays ---")
    for key in ["A","B","C","D","E","F","G","H","I"]:
        sl = parlay(notes[key][1])
        if sl:
            print(notes[key][0], fmt_odds(sl["combined"]), "BE", f"{sl['be']*100:.1f}%", "hit", fmt_p(sl["hit"]))
        else:
            print(notes[key][0], "MISSING", [k for k in notes[key][1] if not legs.get(k)])

if __name__ == "__main__":
    main()
