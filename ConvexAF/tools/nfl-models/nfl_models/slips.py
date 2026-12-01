from __future__ import annotations

from typing import Optional


def decimal(odds: int) -> float:
    return 1 + odds / 100 if odds > 0 else 1 + 100 / abs(odds)


def american_from_dec(d: float) -> int:
    if d <= 1:
        return 0
    if d >= 2:
        return int(round((d - 1) * 100))
    return int(round(-100 / (d - 1)))


def combine(odds_list: list[int]) -> dict:
    d = 1.0
    for o in odds_list:
        d *= decimal(o)
    be = 100 / d
    return {"decimal": round(d, 3), "american": f"+{american_from_dec(d)}", "break_even": round(be, 1)}


def rank_game_legs(consensus: list[dict], min_models: int = 4, min_edge: float = 0.02) -> list[dict]:
    legs = []
    for g in consensus:
        mkt = g.get("market") or {}
        # home / away spread
        if g.get("avg_p_home_cover") is not None:
            if g["home_cover_count"] >= g["away_cover_count"] and (g.get("edge_home") or 0) >= min_edge:
                legs.append(_game_leg(g, "spread", g["home"], mkt.get("home_spread"),
                                     mkt.get("home_spread_price"), g["home_cover_count"],
                                     g["away_cover_count"], g["avg_p_home_cover"], g.get("implied_home_cover"),
                                     g.get("edge_home")))
            if g["away_cover_count"] >= g["home_cover_count"] and (g.get("edge_away") or 0) >= min_edge:
                hs = mkt.get("home_spread")
                away_sp = -hs if hs is not None else None
                legs.append(_game_leg(g, "spread", g["away"], away_sp,
                                     mkt.get("away_spread_price"), g["away_cover_count"],
                                     g["home_cover_count"], 1 - g["avg_p_home_cover"], g.get("implied_away_cover"),
                                     g.get("edge_away")))
        if g.get("avg_p_over") is not None:
            if g["under_count"] >= g["over_count"] and (g.get("edge_under") or 0) >= min_edge:
                legs.append(_game_leg(g, "total", "Under", mkt.get("total"),
                                     mkt.get("under_price"), g["under_count"],
                                     g["over_count"], 1 - g["avg_p_over"], g.get("implied_under"),
                                     g.get("edge_under")))
            if g["over_count"] >= g["under_count"] and (g.get("edge_over") or 0) >= min_edge:
                legs.append(_game_leg(g, "total", "Over", mkt.get("total"),
                                     mkt.get("over_price"), g["over_count"],
                                     g["under_count"], g["avg_p_over"], g.get("implied_over"),
                                     g.get("edge_over")))
    legs.sort(key=lambda x: (-x["model_count"], -(x["edge"] or 0)))
    return legs


def _game_leg(g, kind, side, line, price, yes, no, p, imp, edge):
    return {
        "kind": kind,
        "game_id": g["game_id"],
        "label": f"{g['game_id']} {side} {line}",
        "side": side,
        "line": line,
        "price": price,
        "model_count": yes,
        "model_against": no,
        "model_prob": p,
        "implied": imp,
        "edge": edge,
        "sharp": g.get("sharp_flags") or [],
        "n_models": g["n_models"],
    }


def rank_prop_legs(props: list[dict], min_edge: float = 0.03, min_models: int = 1) -> list[dict]:
    legs = []
    for p in props:
        if p["market"] in ("atd", "first_td"):
            if p.get("avg_p_yes") is None or p.get("over_odds") is None:
                continue
            edge = (p["avg_p_yes"] - (p.get("implied_over") or 0))
            if edge < min_edge or p["n_models"] < min_models:
                continue
            legs.append({
                "kind": p["market"],
                "game_id": p["game_id"],
                "label": f"{p['player']} {p['market']} {p['over_odds']:+d}" if p["over_odds"] else p["player"],
                "player": p["player"],
                "team": p["team"],
                "market": p["market"],
                "line": p["line"],
                "price": p["over_odds"],
                "model_count": p["n_models"],
                "model_prob": p["avg_p_yes"],
                "implied": p.get("implied_over"),
                "edge": edge,
                "hit_rate": p.get("hit_rate"),
                "models": p["models"],
            })
            continue
        # yards / receptions: pick the better of over/under
        for side, edge, price, prob, imp in (
            ("Over", p.get("edge_over"), p.get("over_odds"), p.get("avg_p_over"), p.get("implied_over")),
            ("Under", p.get("edge_under"), p.get("under_odds"),
             (1 - p["avg_p_over"]) if p.get("avg_p_over") is not None else None, p.get("implied_under")),
        ):
            if edge is None or price is None or edge < min_edge or p["n_models"] < min_models:
                continue
            # skip if models are split around the line (range of projs crosses)
            projs = [m["projection"] for m in p["models"] if m.get("projection") is not None]
            if side == "Over" and projs and p.get("line") is not None and min(projs) < p["line"] - 3 and max(projs) > p["line"] + 3:
                continue
            if side == "Under" and projs and p.get("line") is not None and min(projs) < p["line"] - 3 and max(projs) > p["line"] + 3:
                continue
            legs.append({
                "kind": "prop",
                "game_id": p["game_id"],
                "label": f"{p['player']} {side[0]}{p['line']} {p['market']}",
                "player": p["player"],
                "team": p["team"],
                "market": p["market"],
                "side": side,
                "line": p["line"],
                "price": price,
                "model_count": p["n_models"],
                "model_prob": prob,
                "implied": imp,
                "edge": edge,
                "hit_rate": p.get("hit_rate"),
                "models": p["models"],
            })
    legs.sort(key=lambda x: (-x["model_count"], -(x["edge"] or 0)))
    return legs


def build_parlays(game_legs, prop_legs, target=(300, 550), n=5) -> list[dict]:
    """Build a few 2-3 leg slips. Prefer mixing games; flag SGP correlation."""
    # This function is a helper; the report author usually curates. We emit
    # candidate combos that land near +300 to +500 before SGP reprice.
    from itertools import combinations
    pool = [l for l in (game_legs[:12] + prop_legs[:20]) if l.get("price")]
    cands = []
    for k in (2, 3):
        # limit combinations
        top = pool[:18]
        for combo in combinations(range(len(top)), k):
            legs = [top[i] for i in combo]
            games = [l["game_id"] for l in legs]
            prices = [l["price"] for l in legs]
            if any(p is None for p in prices):
                continue
            info = combine(prices)
            am = int(info["american"])
            if not (target[0] - 80 <= am <= target[1] + 120):
                continue
            same = len(set(games)) < len(games)
            # rough independence product, shrink if same-game
            probs = [l["model_prob"] for l in legs if l.get("model_prob") is not None]
            if len(probs) != k:
                continue
            p = 1.0
            for x in probs:
                p *= x
            if same:
                p *= 0.9  # crude correlation haircut
            cands.append({
                "legs": [{"label": l["label"], "price": l["price"], "game_id": l["game_id"],
                          "model_prob": l.get("model_prob"), "implied": l.get("implied"),
                          "edge": l.get("edge"), "hit_rate": l.get("hit_rate")} for l in legs],
                "same_game": same,
                **info,
                "rough_hit": p,
                "score": (sum(l.get("model_count") or 1 for l in legs), sum(l.get("edge") or 0 for l in legs), -abs(am - 400)),
            })
    # unique-ish by label set
    seen, uniq = set(), []
    for c in sorted(cands, key=lambda x: x["score"], reverse=True):
        key = tuple(sorted(l["label"] for l in c["legs"]))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(c)
        if len(uniq) >= n:
            break
    return uniq
