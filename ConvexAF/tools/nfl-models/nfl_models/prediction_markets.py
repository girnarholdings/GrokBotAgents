"""Keyless prediction-market prices (Kalshi, Polymarket intl, Polymarket US).

Added 2026-11-30. GET-only public endpoints, no auth:
  Kalshi:   https://api.elections.kalshi.com/trade-api/v2/events?series_ticker=<S>
            https://api.elections.kalshi.com/trade-api/v2/markets?event_ticker=<E>
            Event tickers look like KXNFLRSHYDS-26NOV30CARTB (date = scheduled US date, AWAY then HOME).
            Series used: KXNFLGAME (ML), KXNFLSPREAD, KXNFLTOTAL, KXNFLTD (anytime/2+/3+ TDs),
            KXNFLFIRSTTD, KXNFLRSHYDS, KXNFLRECYDS, KXNFLPASSYDS, KXNFLREC (ladders "N+").
  Polymarket (intl): https://gamma-api.polymarket.com/events?slug=nfl-<away>-<home>-<UTC date>
            (game lines only: moneyline, spreads, totals, team totals; no player props seen 2026-11-30)
  Polymarket US: https://gateway.polymarket.us/v1/search?query=<teams>  (event slug nfl-<away>-<home>-<ET date>)
            moneyline only; bestBidQuote/bestAskQuote are for the first ("long") outcome.
Prices are $ per $1 contract = probability; we store bid, ask, mid, last, and fetched_at (UTC ISO).
Kalshi ladders are "N+" (>= N); a sportsbook X.5 line maps to P(>= ceil(X.5)); we interpolate
linearly between adjacent strikes and say so.
"""
from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAMMA = "https://gamma-api.polymarket.com"
PMUS = "https://gateway.polymarket.us/v1"
SERIES = ["KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNFLTD", "KXNFLFIRSTTD",
          "KXNFLRSHYDS", "KXNFLRECYDS", "KXNFLPASSYDS", "KXNFLREC"]
KMKT = {"KXNFLTD": "td_ladder", "KXNFLFIRSTTD": "first_td", "KXNFLRSHYDS": "rush_yds",
        "KXNFLRECYDS": "rec_yds", "KXNFLPASSYDS": "pass_yds", "KXNFLREC": "receptions",
        "KXNFLGAME": "moneyline", "KXNFLSPREAD": "spread", "KXNFLTOTAL": "total"}
TEAM_NAMES = {"CAR": "panthers", "TB": "buccaneers"}


def _get(url, timeout=20, tries=4):
    import time, urllib.error
    req = urllib.request.Request(url, headers={"User-Agent": "nfl-models/1.0", "Accept": "application/json"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.loads(r.read().decode())
            time.sleep(0.4)  # stay under Kalshi's public rate limit
            return out
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                time.sleep(1.5 * (i + 1))
                continue
            raise


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def kalshi_event_suffix(date: str, away: str, home: str) -> str:
    d = datetime.strptime(date, "%Y-%m-%d")
    return f"{d.strftime('%y').upper()}{d.strftime('%b').upper()}{d.strftime('%d')}{away}{home}"


def fetch_kalshi(date: str, away: str, home: str) -> list[dict]:
    suf = kalshi_event_suffix(date, away, home)
    rows = []
    for s in SERIES:
        ev = f"{s}-{suf}"
        ts = now_iso()
        try:
            d = _get(f"{KALSHI}/markets?event_ticker={ev}&limit=500")
        except Exception as e:
            rows.append({"venue": "kalshi", "event": ev, "error": str(e), "fetched_at": ts})
            continue
        for m in d.get("markets", []):
            bid, ask = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars"))
            mid = (bid + ask) / 2 if bid is not None and ask is not None and ask > 0 else None
            sub = m.get("yes_sub_title") or ""
            player, strike = sub, _f(m.get("floor_strike"))
            if ":" in sub:
                player, rest = sub.split(":", 1)
                rest = rest.strip().rstrip("+")
                if s not in ("KXNFLSPREAD", "KXNFLTOTAL"):
                    strike = _f(rest)
            rows.append({
                "venue": "kalshi", "series": s, "market": KMKT[s], "event": ev, "ticker": m["ticker"],
                "label": sub, "player": player.strip(), "strike": strike,
                "yes_bid": bid, "yes_ask": ask, "mid": mid, "last": _f(m.get("last_price_dollars")),
                "volume": _f(m.get("volume_fp")), "open_interest": _f(m.get("open_interest_fp")),
                "fetched_at": ts,
                "url": f"https://kalshi.com/markets/{s.lower()}",
            })
    return rows


def fetch_polymarket(date: str, away: str, home: str) -> list[dict]:
    rows = []
    d = datetime.strptime(date, "%Y-%m-%d")
    for day in (d, d + timedelta(days=1)):  # intl slugs use the UTC date (MNF rolls to next day)
        slug = f"nfl-{away.lower()}-{home.lower()}-{day:%Y-%m-%d}"
        ts = now_iso()
        try:
            evs = _get(f"{GAMMA}/events?slug={slug}")
        except Exception as e:
            rows.append({"venue": "polymarket", "slug": slug, "error": str(e), "fetched_at": ts})
            continue
        for ev in evs:
            for m in ev.get("markets", []):
                try:
                    outs = json.loads(m.get("outcomes") or "[]")
                    prices = [float(x) for x in json.loads(m.get("outcomePrices") or "[]")]
                except Exception:
                    outs, prices = [], []
                rows.append({
                    "venue": "polymarket", "slug": slug, "question": m.get("question"),
                    "type": m.get("sportsMarketType"), "line": _f(m.get("line")),
                    "outcomes": outs, "prices": prices,
                    "best_bid": _f(m.get("bestBid")), "best_ask": _f(m.get("bestAsk")),
                    "last": _f(m.get("lastTradePrice")), "liquidity": _f(m.get("liquidity")),
                    "updated_at": m.get("updatedAt"), "fetched_at": ts,
                    "url": f"https://polymarket.com/event/{slug}",
                })
    # Polymarket US
    ts = now_iso()
    try:
        q = urllib.parse.quote(f"{TEAM_NAMES.get(away, away)} {TEAM_NAMES.get(home, home)}")
        s = _get(f"{PMUS}/search?query={q}")
        want = f"nfl-{away.lower()}-{home.lower()}-{date}"
        for ev in s.get("events", []):
            if ev.get("slug") != want:
                continue
            for m in ev.get("markets") or []:
                outs = json.loads(m.get("outcomes") or "[]")
                rows.append({
                    "venue": "polymarket_us", "slug": want, "question": m.get("question"),
                    "type": m.get("sportsMarketType") or m.get("marketType"), "outcomes": outs,
                    "long_outcome": outs[0] if outs else None,
                    "best_bid": _f((m.get("bestBidQuote") or {}).get("value")),
                    "best_ask": _f((m.get("bestAskQuote") or {}).get("value")),
                    "updated_at": m.get("updatedAt"), "fetched_at": ts,
                    "url": f"https://polymarket.us/event/{want}",
                })
    except Exception as e:
        rows.append({"venue": "polymarket_us", "error": str(e), "fetched_at": ts})
    return rows


def _norm(n):
    from nfl_models.consensus import norm_player
    return norm_player(n)


def kalshi_prob(rows, market: str, player: str, line: float | None = None, side: str = "over"):
    """P(yes) from a Kalshi ladder for an X.5 book line (over) or ATD/first TD (line None)."""
    pn = _norm(player)
    if market in ("atd", "two_td"):
        k = 1 if market == "atd" else 2
        c = [r for r in rows if r.get("series") == "KXNFLTD" and _norm(r.get("player", "")) == pn and r.get("strike") == k]
        if c and c[0]["mid"] is not None:
            return c[0]["mid"], c[0], "exact"
        return None, None, "no market"
    if market == "first_td":
        c = [r for r in rows if r.get("series") == "KXNFLFIRSTTD" and _norm(r.get("player", "")) == pn]
        if c and c[0]["mid"] is not None:
            return c[0]["mid"], c[0], "exact"
        return None, None, "no market"
    c = sorted([r for r in rows if r.get("market") == market and _norm(r.get("player", "")) == pn
                and r.get("strike") is not None and r.get("mid") is not None], key=lambda r: r["strike"])
    if not c or line is None:
        return None, None, "no market"
    target = math.floor(line) + 1  # over X.5 == >= X+1
    exact = [r for r in c if r["strike"] == target]
    if exact:
        p, note, ref = exact[0]["mid"], "exact", exact[0]
    else:
        lo = [r for r in c if r["strike"] < target]
        hi = [r for r in c if r["strike"] > target]
        if lo and hi:
            a, b = lo[-1], hi[0]
            w = (target - a["strike"]) / (b["strike"] - a["strike"])
            p = a["mid"] + w * (b["mid"] - a["mid"])
            note, ref = f"interp {a['label']} ({a['mid']:.3f}) / {b['label']} ({b['mid']:.3f})", a
        else:
            return None, None, "outside ladder"
    if side == "under":
        p = 1 - p
    return p, ref, note


def write(date: str, away: str, home: str, outdir: Path) -> dict:
    data = {"date": date, "game": f"{away}@{home}", "fetched_at": now_iso(),
            "kalshi": fetch_kalshi(date, away, home), "polymarket": fetch_polymarket(date, away, home)}
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"prediction_markets_{away}{home}.json").write_text(json.dumps(data, indent=1))
    return data


if __name__ == "__main__":
    import sys
    date, away, home = sys.argv[1], sys.argv[2], sys.argv[3]
    out = Path(__file__).resolve().parents[1] / "runs" / date
    d = write(date, away, home, out)
    ok = [r for r in d["kalshi"] if not r.get("error")]
    print("kalshi rows", len(ok), "errors", [r["event"] for r in d["kalshi"] if r.get("error")])
    print("polymarket rows", len([r for r in d["polymarket"] if not r.get("error")]))
