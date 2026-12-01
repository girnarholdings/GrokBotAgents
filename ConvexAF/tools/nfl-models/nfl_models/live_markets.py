"""Keyless LIVE prediction-market prices (Kalshi, Polymarket, Polymarket US), fetched at call time.

No API key, no login, no cookies. Plain HTTPS GET/POST with a User-Agent, gzip, a per-host gap and 429 backoff
(the same pattern as WalrusQuant/Sports-leader-mcp src/markets/http.ts).

Endpoints
  Kalshi        https://api.elections.kalshi.com/trade-api/v2
                  GET /markets?event_ticker=<E>&limit=1000[&cursor=]   every market of an event, with
                      yes_bid_dollars / yes_ask_dollars / last_price_dollars / status / result
                  GET /markets/<TICKER>                                one market
                  GET /markets/<TICKER>/orderbook                      depth (optional)
  Polymarket    https://gamma-api.polymarket.com/events?slug=<slug>    outcomePrices, bestBid/bestAsk, lastTradePrice,
                                                                       closed, umaResolutionStatus, clobTokenIds, usId
                https://clob.polymarket.com  POST /books [{token_id}]  top of book (bids worst-first -> take max)
                                             GET /midpoint?token_id=
  Polymarket US https://gateway.polymarket.us/v1/markets/aec-<usId>/bbo  bestBid/bestAsk/lastTradePx/currentPx/settlementPx
                (usId comes from the Gamma event, e.g. nfl-car-tb-2026-11-30 -> aec-nfl-car-tb-2026-11-30;
                 the long side is the first team in the slug)

CLI
  python3 -m nfl_models.live_markets --tickers KXNFLGAME-26NOV30CARTB-TB KXNFLGAME-26NOV30CARTB-CAR
  python3 -m nfl_models.live_markets --events KXNFLGAME-26NOV30CARTB
  python3 -m nfl_models.live_markets --run runs/2026-11-30 --game CAR@TB [--book] [--json]
      refreshes prediction_markets_<TAG>.json live -> prediction_markets_<TAG>_live.json and prints the
      leg -> ticker -> live quote table (resolver over picks.json / kalshi_links.json).
"""
from __future__ import annotations
import argparse, datetime as dt, gzip, json, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
PMUS = "https://gateway.polymarket.us/v1"
UA = "nfl-models-live/1.0 (+keyless public market data)"
HOST_GAP = {"api.elections.kalshi.com": 0.25, "gamma-api.polymarket.com": 0.08,
            "clob.polymarket.com": 0.04, "gateway.polymarket.us": 0.05}
_locks: dict[str, threading.Lock] = {}
_last: dict[str, float] = {}


def now_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def et_clock(iso):
    if not iso: return "—"
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%-I:%M:%S %p ET")


def http_json(url, body=None, timeout=10, tries=4):
    host = urllib.parse.urlparse(url).hostname
    lock = _locks.setdefault(host, threading.Lock())
    err = None
    for i in range(tries):
        with lock:  # serialize per host with a minimum gap
            w = HOST_GAP.get(host, 0.1) - (time.time() - _last.get(host, 0))
            if w > 0: time.sleep(w)
            _last[host] = time.time()
        h = {"User-Agent": UA, "Accept": "application/json", "Accept-Encoding": "gzip"}
        data = None
        if body is not None:
            data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
                return json.loads(raw)
        except urllib.error.HTTPError as ex:
            err = ex
            if ex.code == 429 or ex.code >= 500:
                ra = ex.headers.get("Retry-After")
                time.sleep(min(float(ra) if ra and ra.replace('.', '').isdigit() else 0.4 * 2 ** i, 8)); continue
            raise
        except Exception as ex:
            err = ex; time.sleep(0.3 * 2 ** i)
    raise err


def _f(x):
    if isinstance(x, dict): x = x.get("value")
    try: return None if x in (None, "") else float(x)
    except Exception: return None


def mid_of(bid, ask, last=None):
    """Mid of a two-sided book; falls back to last trade if one side is empty (bid 0 / ask 1)."""
    if bid is not None and ask is not None and ask > 0 and bid > 0 and ask >= bid: return round((bid + ask) / 2, 4)
    if last is not None and last > 0: return last
    if ask is not None and ask > 0: return ask / 2  # only an offer: crude
    return None


# ---------------- Kalshi ----------------
def kalshi_quote(m: dict, ts: str) -> dict:
    bid, ask, last = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars")), _f(m.get("last_price_dollars"))
    if bid is None and m.get("yes_bid") is not None: bid = m["yes_bid"] / 100
    if ask is None and m.get("yes_ask") is not None: ask = m["yes_ask"] / 100
    if last is None and m.get("last_price") is not None: last = m["last_price"] / 100
    status, result = m.get("status"), (m.get("result") or "")
    if result in ("yes", "no"):
        mid = 1.0 if result == "yes" else 0.0
    else:
        mid = mid_of(bid, ask, last)
    return {"ticker": m.get("ticker"), "event": m.get("event_ticker"), "yes_bid": bid, "yes_ask": ask,
            "last": last, "mid": mid, "status": status, "result": result or None,
            "volume": _f(m.get("volume_fp") or m.get("volume")), "close_time": m.get("close_time"),
            "fetched_at": ts, "live": True}


def kalshi_event(event_ticker: str) -> dict[str, dict]:
    out, cursor = {}, ""
    while True:
        u = f"{KALSHI}/markets?event_ticker={event_ticker}&limit=1000" + (f"&cursor={cursor}" if cursor else "")
        d = http_json(u); ts = now_iso()
        for m in d.get("markets", []): out[m["ticker"]] = kalshi_quote(m, ts)
        cursor = d.get("cursor") or ""
        if not cursor or not d.get("markets"): return out


def kalshi_tickers(tickers) -> dict[str, dict]:
    out = {}
    for t in tickers:
        d = http_json(f"{KALSHI}/markets/{t}"); out[t] = kalshi_quote(d["market"], now_iso())
    return out


def kalshi_book(ticker):
    d = http_json(f"{KALSHI}/markets/{ticker}/orderbook")
    return d.get("orderbook_fp") or d.get("orderbook")


# ---------------- Polymarket ----------------
def gamma_event(slug: str) -> dict | None:
    d = http_json(f"{GAMMA}/events?slug={urllib.parse.quote(slug)}")
    return d[0] if d else None


def clob_books(token_ids):
    out = {}
    ids = [t for t in dict.fromkeys(token_ids) if t]
    for i in range(0, len(ids), 40):
        rows = http_json(f"{CLOB}/books", body=[{"token_id": t} for t in ids[i:i + 40]])
        for b in rows or []:
            bids = [float(x["price"]) for x in b.get("bids", [])]; asks = [float(x["price"]) for x in b.get("asks", [])]
            bb, ba = (max(bids) if bids else None), (min(asks) if asks else None)
            out[b.get("asset_id")] = {"bid": bb, "ask": ba, "mid": mid_of(bb, ba)}
    return out


def poly_event_quotes(slug: str, book=False) -> dict[str, dict]:
    """question -> {outcomes, prices, best_bid, best_ask, last, closed, resolution, fetched_at}"""
    ev = gamma_event(slug); ts = now_iso(); out = {}
    if not ev: return out
    books = {}
    if book:
        toks = []
        for m in ev.get("markets", []): toks += json.loads(m.get("clobTokenIds") or "[]")
        try: books = clob_books(toks)
        except Exception: books = {}
    for m in ev.get("markets", []):
        outs = json.loads(m.get("outcomes") or "[]"); toks = json.loads(m.get("clobTokenIds") or "[]")
        prices = [float(x) for x in json.loads(m.get("outcomePrices") or "[]")]
        src = "gamma_outcome_prices"
        if books and toks and all(books.get(t, {}).get("mid") is not None for t in toks):
            prices = [books[t]["mid"] for t in toks]; src = "clob_book"
        out[m.get("question")] = {"slug": slug, "question": m.get("question"), "outcomes": outs, "prices": prices,
                                  "best_bid": _f(m.get("bestBid")), "best_ask": _f(m.get("bestAsk")),
                                  "last": _f(m.get("lastTradePrice")), "closed": bool(m.get("closed")),
                                  "resolution": m.get("umaResolutionStatus"), "updated_at": m.get("updatedAt"),
                                  "price_source": src, "fetched_at": ts, "live": True, "us_id": ev.get("usId")}
    return out


def poly_us_bbo(us_id: str) -> dict | None:
    slug = us_id if us_id.startswith("aec-") else f"aec-{us_id}"
    d = http_json(f"{PMUS}/markets/{slug}/bbo"); md = d.get("marketData") or {}
    bid, ask = _f(md.get("bestBid")), _f(md.get("bestAsk"))
    return {"slug": slug, "best_bid": bid, "best_ask": ask, "mid": mid_of(bid, ask, _f(md.get("lastTradePx"))),
            "last": _f(md.get("lastTradePx")), "current": _f(md.get("currentPx")),
            "settlement": _f(md.get("settlementPx")), "fetched_at": now_iso(), "live": True}


# ---------------- snapshot refresh ----------------
def refresh_snapshot(pm: dict, book=False, workers=4) -> dict:
    """Return a copy of a prediction_markets_<TAG>.json dict with every row re-priced live.
    Rows whose live fetch failed keep their snapshot price and get stale=True + snapshot fetched_at."""
    t0 = time.time()
    snap_at = pm.get("fetched_at")
    new = json.loads(json.dumps(pm))
    new["snapshot_fetched_at"] = snap_at
    errors = []
    events = sorted({r["event"] for r in new.get("kalshi", []) if r.get("event")})
    slugs = sorted({r["slug"] for r in new.get("polymarket", []) if r.get("venue") == "polymarket" and r.get("slug")})

    def kjob(ev):
        try: return ev, kalshi_event(ev), None
        except Exception as ex: return ev, {}, str(ex)

    def pjob(sl):
        try: return sl, poly_event_quotes(sl, book), None
        except Exception as ex: return sl, {}, str(ex)

    with ThreadPoolExecutor(workers) as ex:
        kres = list(ex.map(kjob, events)); pres = list(ex.map(pjob, slugs))
    kq = {}
    for ev, q, err in kres:
        kq.update(q)
        if err: errors.append(f"kalshi {ev}: {err}")
    nk_live = 0
    for r in new.get("kalshi", []):
        q = kq.get(r["ticker"])
        if q:
            r.update(yes_bid=q["yes_bid"], yes_ask=q["yes_ask"], last=q["last"], mid=q["mid"], status=q["status"],
                     result=q["result"], fetched_at=q["fetched_at"], live=True, stale=False)
            nk_live += 1
        else:
            r.update(live=False, stale=True, stale_at=r.get("fetched_at") or snap_at)
    pq, us_id = {}, None
    for sl, q, err in pres:
        for k, v in q.items(): pq[(sl, k)] = v; us_id = us_id or v.get("us_id")
        if err: errors.append(f"polymarket {sl}: {err}")
    np_live = 0
    for r in new.get("polymarket", []):
        if r.get("venue") == "polymarket":
            q = pq.get((r.get("slug"), r.get("question")))
            if q:
                r.update(prices=q["prices"], best_bid=q["best_bid"], best_ask=q["best_ask"], last=q["last"],
                         closed=q["closed"], resolution=q["resolution"], updated_at=q["updated_at"],
                         price_source=q["price_source"], fetched_at=q["fetched_at"], live=True, stale=False)
                np_live += 1
            else:
                r.update(live=False, stale=True, stale_at=r.get("fetched_at") or snap_at)
        elif r.get("venue") == "polymarket_us":
            try:
                q = poly_us_bbo(us_id or r["slug"])
                r.update(best_bid=q["best_bid"], best_ask=q["best_ask"], mid=q["mid"], last=q["last"],
                         settlement=q["settlement"], us_market=q["slug"], fetched_at=q["fetched_at"], live=True, stale=False)
                np_live += 1
            except Exception as ex2:
                errors.append(f"polymarket_us {r.get('slug')}: {ex2}")
                r.update(live=False, stale=True, stale_at=r.get("fetched_at") or snap_at)
    new["fetched_at"] = now_iso()
    new["live_summary"] = {"kalshi_live": nk_live, "kalshi_total": len(new.get("kalshi", [])),
                           "poly_live": np_live, "poly_total": len(new.get("polymarket", [])),
                           "errors": errors, "seconds": round(time.time() - t0, 2),
                           "kalshi_events": len(events), "poly_events": len(slugs)}
    return new


def resolve_legs(run_dir: Path, game: str, pm_live: dict, pm_snap: dict | None = None):
    """Map every leg/game line in picks.json to its Kalshi ticker (+ Polymarket slug) and attach live & snapshot."""
    from nfl_models import dashboard as D
    rd = lambda n, d=None: json.loads((run_dir / n).read_text()) if (run_dir / n).exists() else d
    tag = game.replace("@", "")
    picks = rd("picks.json"); props = rd(f"props_{tag}.json", {}); run = rd("run.json", {})
    live = D.build_legs(picks, props, pm_live, run)
    snap = D.build_legs(picks, props, pm_snap, run) if pm_snap else {}
    links = rd("kalshi_links.json", {})
    rows = []
    for lid, r in live.items():
        rows.append({"leg": lid, "label": r["label"], "ticker": r.get("kalshi_ticker"), "event": r.get("kalshi_event"),
                     "url": (links.get(r.get("kalshi_event") or "", {}) or {}).get("url"),
                     "kalshi_live": r.get("kalshi"), "kalshi_snapshot": (snap.get(lid) or {}).get("kalshi"),
                     "poly_live": r.get("poly"), "poly_snapshot": (snap.get(lid) or {}).get("poly"),
                     "note": r.get("kalshi_note")})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tickers", nargs="*"); ap.add_argument("--events", nargs="*")
    ap.add_argument("--poly-slug", nargs="*"); ap.add_argument("--poly-us", nargs="*")
    ap.add_argument("--run"); ap.add_argument("--game", default="CAR@TB")
    ap.add_argument("--book", action="store_true", help="Polymarket prices from CLOB /books instead of Gamma")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = {}
    if a.tickers: res["kalshi_tickers"] = kalshi_tickers(a.tickers)
    for ev in a.events or []: res.setdefault("kalshi_events", {})[ev] = kalshi_event(ev)
    for sl in a.poly_slug or []: res.setdefault("polymarket", {})[sl] = poly_event_quotes(sl, a.book)
    for u in a.poly_us or []: res.setdefault("polymarket_us", {})[u] = poly_us_bbo(u)
    if a.run:
        rd = Path(a.run); tag = a.game.replace("@", "")
        snap = json.loads((rd / f"prediction_markets_{tag}.json").read_text())
        live = refresh_snapshot(snap, a.book)
        (rd / f"prediction_markets_{tag}_live.json").write_text(json.dumps(live, indent=1))
        rows = resolve_legs(rd, a.game, live, snap)
        (rd / "live_prices.json").write_text(json.dumps({"fetched_at": live["fetched_at"], "summary": live["live_summary"], "legs": rows}, indent=1))
        res["summary"] = live["live_summary"]; res["legs"] = rows
        if not a.json:
            p = lambda x: "—" if x is None else f"{x*100:.1f}%"
            print(f"live fetch {et_clock(live['fetched_at'])}  {live['live_summary']}")
            for r in rows:
                print(f"  {r['leg']:14s} {str(r['ticker']):40s} live {p(r['kalshi_live']):>7s}  snap {p(r['kalshi_snapshot']):>7s}  {r['label']}")
            return
    if a.json or not a.run:
        json.dump(res, sys.stdout, indent=1, default=str); print()


if __name__ == "__main__":
    main()
