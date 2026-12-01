from __future__ import annotations

import math
from collections import defaultdict
from typing import Optional

SPREAD_SD = 13.0
TOTAL_SD = 13.5


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))



def invphi(p: float) -> float:
    """Inverse standard normal CDF (Acklam)."""
    if p is None:
        return None
    if p <= 0:
        return -6.0
    if p >= 1:
        return 6.0
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577509590705e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5]) * q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def implied(odds: Optional[int]) -> Optional[float]:
    if odds is None:
        return None
    if odds > 0:
        return 100 / (odds + 100)
    return -odds / (-odds + 100)


def no_vig(a: Optional[int], b: Optional[int]) -> tuple[Optional[float], Optional[float]]:
    ia, ib = implied(a), implied(b)
    if ia is None or ib is None or ia + ib <= 0:
        return ia, ib
    s = ia + ib
    return ia / s, ib / s


def p_home_covers(model_margin: float, home_spread: float, sd: float = SPREAD_SD) -> float:
    # home covers if margin + home_spread > 0? If home_spread is +1.5, home covers if margin > -1.5
    return phi((model_margin - (-home_spread if False else -home_spread) ) / sd) if False else phi((model_margin + home_spread) / sd)


def p_over(model_total: float, market_total: float, sd: float = TOTAL_SD) -> float:
    return phi((model_total - market_total) / sd)


def sasser_p_over(proj: float, line: float, lower: Optional[float], upper: Optional[float]) -> Optional[float]:
    if lower is None or upper is None or upper <= lower:
        # heuristic residual SD ~ 35 pass / 25 rush / 22 rec
        return None
    sd = (upper - lower) / 2.563  # 80% interval ≈ ±1.28155 sd
    if sd <= 0:
        return None
    return 1 - phi((line - proj) / sd)


def merge_markets(results) -> dict:
    """game_id -> best-effort MarketLine fields, prefer dk_splits then espn_dk."""
    out = {}
    order = {"dk_splits": 0, "espn_dk": 1, "vegasinsider": 2, "rotowire_dk": 3}
    rows = []
    for r in results:
        for m in r.markets:
            rows.append(m)
    rows.sort(key=lambda m: order.get(m.source, 9))
    for m in rows:
        cur = out.setdefault(m.game_id, {})
        for k, v in m.to_dict().items():
            if k in ("source", "fetched_at", "notes", "line_move_notes") and v:
                cur.setdefault("_meta", []).append(f"{m.source}:{v}" if k != "source" else m.source)
                if k == "line_move_notes":
                    cur["line_move_notes"] = v
                continue
            if v is not None and cur.get(k) is None:
                cur[k] = v
        # always keep identifiers
        cur["game_id"] = m.game_id
        cur["home"] = m.home
        cur["away"] = m.away
    return out



import re as _re

def norm_player(name: str) -> str:
    s = (name or "").lower()
    s = s.replace(".", " ").replace("'", "").replace("'", "").replace("-", " ")
    s = _re.sub(r"[^a-z0-9 ]+", " ", s)
    s = _re.sub(r"\s+", " ", s).strip()
    s = _re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    s = _re.sub(r"\s+", " ", s).strip()
    return _ALIASES.get(s, s)


_ALIASES = {
    "kenneth gainwell": "kenny gainwell",
    "cameron ward": "cam ward",
}


def last_name(name: str) -> str:
    parts = norm_player(name).split()
    return parts[-1] if parts else ""


def remap_unordered_props(props, markets: dict):
    """Map 'CHI/DET' style ids onto AWAY@HOME using the market slate."""
    index = {}
    for gid, m in markets.items():
        if "@" in gid:
            a, h = gid.split("@", 1)
            index[frozenset([a, h])] = gid
    team_to_gid = {}
    # Prefer games with a live price (spread/total) over opener-only rows
    # (e.g. VegasInsider lists next week's openers, which used to steal TB -> LAR@TB).
    def _live(g):
        m = markets.get(g) or {}
        return m.get("home_spread") is not None or m.get("total") is not None
    for gid in sorted(index.values(), key=lambda g: _live(g)):
        a, h = gid.split("@", 1)
        team_to_gid[a] = gid
        team_to_gid[h] = gid
    for p in props:
        if "/" in (p.game_id or "") and "@" not in p.game_id:
            a, b = p.game_id.split("/", 1)
            p.game_id = index.get(frozenset([a, b]), p.game_id)
        elif (not p.game_id) or p.game_id.startswith("?@"):
            if p.team and p.team in team_to_gid:
                p.game_id = team_to_gid[p.team]
    return props


def game_consensus(results, markets: dict) -> list[dict]:
    by_game = defaultdict(list)
    for r in results:
        if not r.ok:
            continue
        for g in r.games:
            by_game[g.game_id].append(g)
    out = []
    for gid, models in sorted(by_game.items()):
        mkt = markets.get(gid) or {}
        home, away = mkt.get("home") or (gid.split("@")[1] if "@" in gid else "?"), mkt.get("away") or (gid.split("@")[0] if "@" in gid else "?")
        hs = mkt.get("home_spread")
        tot = mkt.get("total")
        rows = []
        home_cover = away_cover = 0
        overs = unders = 0
        p_covers, p_overs = [], []
        for g in models:
            spread = g.spread_proj
            if spread is None and g.home_win_prob is not None:
                spread = invphi(g.home_win_prob) * SPREAD_SD
            rec = {
                "source": g.source,
                "spread_proj": spread,
                "total_proj": g.total_proj,
                "home_win_prob": g.home_win_prob,
                "notes": g.notes if spread == g.spread_proj else ((g.notes or "") + " (margin from win%)").strip(),
            }
            if spread is not None and hs is not None:
                rec["p_home_cover"] = p_home_covers(spread, hs)
                p_covers.append(rec["p_home_cover"])
                # count sides with a 0.25-pt buffer
                if spread > -hs + 0.25:
                    home_cover += 1
                elif spread < -hs - 0.25:
                    away_cover += 1
            if g.total_proj is not None and tot is not None:
                rec["p_over"] = p_over(g.total_proj, tot)
                p_overs.append(rec["p_over"])
                if g.total_proj > tot + 0.25:
                    overs += 1
                elif g.total_proj < tot - 0.25:
                    unders += 1
            rows.append(rec)
        avg_p = sum(p_covers) / len(p_covers) if p_covers else None
        avg_po = sum(p_overs) / len(p_overs) if p_overs else None
        imp_h = implied(mkt.get("home_spread_price"))
        imp_a = implied(mkt.get("away_spread_price"))
        nv_h, nv_a = no_vig(mkt.get("home_spread_price"), mkt.get("away_spread_price"))
        imp_o = implied(mkt.get("over_price"))
        imp_u = implied(mkt.get("under_price"))
        sharp = []
        sh, st = mkt.get("spread_handle_home_pct"), mkt.get("spread_tickets_home_pct")
        if sh is not None and st is not None and abs(sh - st) >= 15:
            sharp.append(f"spread handle {sh:.0f}% vs tickets {st:.0f}%")
        ho, to = mkt.get("total_handle_over_pct"), mkt.get("total_tickets_over_pct")
        if ho is not None and to is not None and abs(ho - to) >= 15:
            sharp.append(f"total over handle {ho:.0f}% vs tickets {to:.0f}%")
        if mkt.get("line_move_notes"):
            sharp.append(mkt["line_move_notes"])
        out.append({
            "game_id": gid, "home": home, "away": away, "market": mkt,
            "models": rows,
            "home_cover_count": home_cover, "away_cover_count": away_cover,
            "over_count": overs, "under_count": unders,
            "avg_p_home_cover": avg_p,
            "avg_p_over": avg_po,
            "implied_home_cover": imp_h, "implied_away_cover": imp_a,
            "novig_home_cover": nv_h,
            "implied_over": imp_o, "implied_under": imp_u,
            "edge_home": (avg_p - imp_h) if avg_p is not None and imp_h else None,
            "edge_away": ((1 - avg_p) - imp_a) if avg_p is not None and imp_a else None,
            "edge_over": (avg_po - imp_o) if avg_po is not None and imp_o else None,
            "edge_under": ((1 - avg_po) - imp_u) if avg_po is not None and imp_u else None,
            "sharp_flags": sharp,
            "n_models": len(models),
        })
    return out


def prop_consensus(results, markets: dict) -> list[dict]:
    props = []
    for r in results:
        if r.ok:
            props.extend(r.props)
    remap_unordered_props(props, markets)
    # Index DK prices and Sasser/CL projections by (game, player lower, market)
    def key(p):
        return (p.game_id, norm_player(p.player or ""), p.market)

    by = defaultdict(list)
    for p in props:
        by[key(p)].append(p)
    out = []
    for k, group in by.items():
        gid, player, market = k
        dk = [p for p in group if p.source == "rotowire_dk"]
        models = [p for p in group if p.source != "rotowire_dk"]
        if not models:
            continue
        line = next((p.line for p in dk if p.line is not None), None)
        if line is None:
            line = next((p.line for p in models if p.line is not None), None)
        over_odds = next((p.over_odds for p in dk if p.over_odds is not None), None)
        under_odds = next((p.under_odds for p in dk if p.under_odds is not None), None)
        # ATD/first TD: DK stores the yes price on over_odds
        model_rows, p_overs = [], []
        for p in models:
            rec = {"source": p.source, "projection": p.projection, "prob": p.prob,
                   "lower": p.lower, "upper": p.upper, "hit_over": p.hit_over, "hit_n": p.hit_n,
                   "notes": p.notes}
            if market in ("atd", "first_td") and p.prob is not None:
                rec["p_yes"] = p.prob
                p_overs.append(p.prob)
            elif p.projection is not None and line is not None and market not in ("atd", "first_td"):
                po = sasser_p_over(p.projection, line, p.lower, p.upper)
                if po is None:
                    # heuristic SDs
                    sd = {"pass_yds": 45, "rush_yds": 28, "rec_yds": 24, "receptions": 1.6, "pass_att": 4.0, "pass_cmp": 3.0, "pass_td": 0.9, "pass_int": 0.6, "rush_att": 3.0, "kick_pts": 3.0, "rush_rec_yds": 32, "long_rush": 8.0, "qb_rush_yds": 12}.get(market, 30)
                    po = 1 - phi((line - p.projection) / sd)
                rec["p_over"] = po
                p_overs.append(po)
            model_rows.append(rec)
        avg = sum(p_overs) / len(p_overs) if p_overs else None
        hit = None
        sasser = next((p for p in models if p.source == "sasser" and p.hit_n), None)
        if sasser and sasser.hit_n:
            hit = f"{sasser.hit_over}/{sasser.hit_n}"
        n_over = n_under = n_push = 0
        for p in models:
            if p.projection is not None and line is not None and market not in ("atd", "first_td", "last_td", "two_td"):
                if p.projection > line:
                    n_over += 1
                elif p.projection < line:
                    n_under += 1
                else:
                    n_push += 1
        out.append({
            "game_id": gid,
            "player": models[0].player,
            "team": models[0].team,
            "market": market,
            "line": line,
            "over_odds": over_odds,
            "under_odds": under_odds,
            "models": model_rows,
            "avg_p_over": avg if market not in ("atd", "first_td") else None,
            "avg_p_yes": avg if market in ("atd", "first_td") else None,
            "implied_over": implied(over_odds),
            "implied_under": implied(under_odds),
            "edge_over": (avg - implied(over_odds)) if avg is not None and implied(over_odds) else None,
            "edge_under": ((1 - avg) - implied(under_odds)) if avg is not None and implied(under_odds) and market not in ("atd", "first_td") else None,
            "hit_rate": hit,
            "n_models": len(models),
            "n_over": n_over,
            "n_under": n_under,
            "n_push": n_push,
        })
    return out
