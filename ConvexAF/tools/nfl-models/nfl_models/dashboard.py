"""Render a single-file, offline picks dashboard for one run folder.

Usage:
  PYTHONPATH=/workspace/nfl-models python3 -m nfl_models.dashboard runs/2026-11-30 \
      [--game CAR@TB] [--verify-links] [--pdf] [--copy-to /workspace/dashboards]

Inputs (run folder):
  picks.json                    curated final-state slips/legs/cuts/news (required)
  props_CARTB.json              per-prop models, prices, implied (scripts/mnf_props.py)
  prediction_markets_CARTB.json Kalshi + Polymarket snapshot (nfl_models.prediction_markets). At render time every
                                row is RE-PRICED LIVE via nfl_models.live_markets (keyless Kalshi/Gamma/CLOB/Polymarket US);
                                the result is saved as prediction_markets_CARTB_live.json. If the live fetch fails the
                                snapshot is used and every price is labelled STALE with its timestamp. --no-live skips it.
  run.json                      game-side consensus + market
  x_picks.json                  X alpha rows (scripts/x_sweep.py)
  kalshi_links.json             cached Kalshi URL resolution/verification (written here)
Every number shown comes from these files; nothing is invented. Missing values render as "—".
"""
from __future__ import annotations
import argparse, datetime as dt, html, json, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
KALSHI_API = "https://api.elections.kalshi.com/trade-api/v2"
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
e = lambda s: html.escape("" if s is None else str(s))


# ---------- odds helpers ----------
def implied(odds):
    if odds is None: return None
    return 100 / (odds + 100) if odds > 0 else -odds / (-odds + 100)

def dec(odds): return 1 + (odds / 100 if odds > 0 else 100 / -odds)

def american(d):
    return f"+{round((d - 1) * 100)}" if d >= 2 else f"{round(-100 / (d - 1))}"

def pct(p, nd=1): return "—" if p is None else f"{p * 100:.{nd}f}%"

def fmt_odds(o): return "—" if o is None else (f"+{o}" if o > 0 else str(o))

def to_et(iso):
    if not iso: return "—"
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET)
    return t.strftime("%-I:%M %p ET")

def slugify(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------- Kalshi link resolution ----------
def _get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nfl-models/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())

def _verify_with_chrome(url, event):
    """Kalshi web pages sit behind a Vercel checkpoint for plain curl; headless Chrome passes it.
    Unknown event slugs silently redirect to the series' current event, so a page title alone proves
    nothing: we require the page's canonical/og:url to name this exact event ticker (or, for game
    pages that canonicalise to /matchups/, the event ticker to appear in the page data)."""
    if not CHROME: return None, "no chrome"
    try:
        out = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
                              "--virtual-time-budget=12000", "--dump-dom", url],
                             capture_output=True, text=True, timeout=60).stdout
    except Exception as ex:
        return False, f"error {ex}"
    m = re.search(r"<title>([^<]*)", out); title = html.unescape(m.group(1)) if m else ""
    canon = " ".join(re.findall(r'(?:rel="canonical" href|og:url" content)="([^"]*)', out)).lower()
    if "security checkpoint" in title.lower(): return False, title
    ok = event.lower() in canon or ("kalshi.com/matchups/" in canon and event.upper() in out)
    return ok, f"{title} | canonical: {canon.split()[0] if canon else '-'}"

def resolve_kalshi_links(run_dir: Path, events: dict, verify: bool):
    """events: {event_ticker: series_ticker}. Returns {event: {url, title, verified, checked_at}}; cached."""
    cache_p = run_dir / "kalshi_links.json"
    cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    for ev, series in sorted(events.items()):
        c = cache.get(ev, {})
        if not c.get("url"):
            try:
                st = _get_json(f"{KALSHI_API}/series/{series}")["series"]["title"]
                time.sleep(0.4)
                ev_title = _get_json(f"{KALSHI_API}/events/{ev}")["event"].get("title")
                time.sleep(0.4)
            except Exception as ex:
                cache[ev] = {"url": None, "error": str(ex)}; continue
            c = {"series": series, "series_title": st, "event_title": ev_title,
                 "url": f"https://kalshi.com/markets/{series.lower()}/{slugify(st)}/{ev.lower()}"}
        if verify and not c.get("verified"):
            ok, title = _verify_with_chrome(c["url"], ev)
            c.update(verified=ok, page_title=title, checked_at=dt.datetime.now(ET).strftime("%-I:%M %p ET"))
        cache[ev] = c
    cache_p.write_text(json.dumps(cache, indent=1))
    return cache


# ---------- data assembly ----------
def kalshi_ladder(km, series, player):
    rows = [x for x in km if x["series"] == series and (x.get("player") or "").startswith(player)]
    return sorted([(x["strike"], x["mid"], x["ticker"], x["event"]) for x in rows if x["strike"] is not None])

def kalshi_over(km, series, player, line):
    """Kalshi ladders are 'N+'. Book X.5 over == N+ with N = X+0.5. Linear interp between rungs."""
    lad = kalshi_ladder(km, series, player)
    if not lad: return None, None, None, "no Kalshi market"
    n = line + 0.5
    for s, m, t, ev in lad:
        if s == n: return m, t, ev, f"exact {int(s)}+"
    lo = [r for r in lad if r[0] < n]; hi = [r for r in lad if r[0] > n]
    if lo and hi:
        (s0, m0, t0, ev), (s1, m1, t1, _) = lo[-1], hi[0]
        return m0 + (m1 - m0) * (n - s0) / (s1 - s0), t0, ev, f"interp {int(s0)}+ ({m0:.3f}) / {int(s1)}+ ({m1:.3f})"
    s, m, t, ev = (hi[0] if hi else lo[-1])
    return m, t, ev, f"proxy {int(s)}+ rung (line outside ladder)"

def build_legs(picks, props, pm, run):
    km = pm.get("kalshi", []); poly = pm.get("polymarket", [])
    prop_idx = {}
    for p in props.get("props", []):
        prop_idx.setdefault((p["player"].lower(), p["market"]), p)
    def find_prop(player, market):
        k = (player.lower(), market)
        if k in prop_idx: return prop_idx[k]
        for (pl, mk), p in prop_idx.items():
            if mk == market and (pl.startswith(player.lower()) or player.lower().startswith(pl)): return p
            if mk == market and pl.split()[-1] == player.lower().split()[-1] and pl.split()[0][:4] == player.lower().split()[0][:4]: return p
        return None
    cons = next((c for c in run.get("consensus", []) if c["game_id"] == picks["game_id"]), None)
    out = {}
    for lid, L in picks["legs"].items():
        r = dict(id=lid, label=L["label"], bear=L.get("bear"), kind=L["kind"], models=[], kalshi=None,
                 kalshi_note=None, kalshi_ticker=None, kalshi_event=None, poly=None, poly_slug=None)
        kz = L.get("kalshi") or {}
        if L["kind"] == "prop":
            p = find_prop(L["player"], L["market"])
            side = L["side"]
            if p is None:
                r.update(price=None, model_p=None, implied=None); out[lid] = r; continue
            if side == "yes":
                r["price"] = p["over_odds"]; r["model_p"] = p.get("avg_p_yes")
                r["models"] = [(m["source"], m["value"], m["p"]) for m in p["models"]]
                lad = [x for x in km if x["series"] == kz.get("series") and (x.get("player") or "").startswith(kz.get("player", "")) and x["strike"] == 1.0]
                if lad:
                    r.update(kalshi=lad[0]["mid"], kalshi_ticker=lad[0]["ticker"], kalshi_event=lad[0]["event"], kalshi_note="1+ TD")
                else:
                    r["kalshi_note"] = "no Kalshi market"
            else:
                over = side == "over"
                r["price"] = p["over_odds"] if over else p["under_odds"]
                ap = p.get("avg_p_over")
                r["model_p"] = None if ap is None else (ap if over else 1 - ap)
                r["models"] = [(m["source"], m["value"], m["p"] if over else 1 - m["p"]) for m in p["models"]]
                k, t, ev, note = kalshi_over(km, kz.get("series"), kz.get("player", L["player"]), p["line"])
                if k is not None and not over: k = 1 - k
                r.update(kalshi=k, kalshi_ticker=t, kalshi_event=ev, kalshi_note=note)
            r["implied"] = implied(r["price"]); r["hit_rate"] = p.get("hit_rate")
            r["poly_note"] = "no Polymarket prop market"
        elif L["kind"] == "game":
            r["price"] = L["price"]; r["implied"] = implied(L["price"])
            if cons and L.get("market") == "total":
                over = L.get("side", "over") == "over"
                ap = cons.get("avg_p_over")
                r["model_p"] = None if ap is None else (ap if over else 1 - ap)
                for m in cons["models"]:
                    po = m.get("p_over")
                    if po is None or m.get("total_proj") is None: continue
                    r["models"].append((m["source"], f"total {m['total_proj']:.1f}", po if over else 1 - po))
                r["agree"] = cons["over_count"] if over else cons["under_count"]
                r["n_models"] = cons["over_count"] + cons["under_count"]
            elif cons:
                away = L.get("side") == "away" or (L.get("side") != "home" and (L["label"].lower().startswith(("panthers", "car")) or cons["away"] in L["label"]))
                r["model_p"] = cons["avg_p_home_cover"] and (1 - cons["avg_p_home_cover"] if away else cons["avg_p_home_cover"])
                for m in cons["models"]:
                    pc = m.get("p_home_cover")
                    if pc is None: continue
                    r["models"].append((m["source"], f"{cons['home']} by {m['spread_proj']:.1f}", 1 - pc if away else pc))
                r["agree"] = cons["away_cover_count"] if away else cons["home_cover_count"]
                r["n_models"] = cons["n_models"]
            x = next((x for x in km if x["ticker"] == kz.get("ticker")), None)
            if x:
                r.update(kalshi=(1 - x["mid"]) if kz.get("invert") else x["mid"], kalshi_ticker=x["ticker"],
                         kalshi_event=x["event"], kalshi_note=kz.get("desc"))
            pq = L.get("poly")
            if pq:
                pm_row = next((q for q in poly if q.get("question") == pq["question"]), None)
                if pm_row:
                    i = pm_row["outcomes"].index(pq["outcome"])
                    r.update(poly=pm_row["prices"][i], poly_slug=pm_row["slug"], poly_at=to_et(pm_row.get("updated_at")))
        elif L["kind"] == "first_td":
            r["price"] = L["price"]; r["implied"] = implied(L["price"])
            r["model_p"] = L["model"]["p"]; r["models"] = [(L["model"]["source"], None, L["model"]["p"])]
            x = next((x for x in km if x["series"] == kz.get("series") and (x.get("player") or "").startswith(kz["player"])), None)
            if x: r.update(kalshi=x["mid"], kalshi_ticker=x["ticker"], kalshi_event=x["event"], kalshi_note="first TD")
            else: r["kalshi_note"] = "no Kalshi market"
            r["poly_note"] = "no Polymarket prop market"
        out[lid] = r
    return out

def game_lines(run, pm, picks):
    mk = run.get("markets", {}).get(picks["game_id"], {})
    km = pm.get("kalshi", []); poly = pm.get("polymarket", [])
    g = lambda t: next((x for x in km if x["ticker"] == t), None)
    tag = picks["game_id"].replace("@", "")
    ev_date = next((x["event"].split("-")[1] for x in km if x["series"] == "KXNFLGAME"), None)
    rows = []
    if ev_date:
        ml_tb = g(f"KXNFLGAME-{ev_date}-{mk.get('home','TB')}")
        sp = g(f"KXNFLSPREAD-{ev_date}-{mk.get('home','TB')}{int(abs(mk.get('home_spread', -3.5)) + 0.5)}")
        tot = g(f"KXNFLTOTAL-{ev_date}-{int(mk.get('total', 43.5) + 0.5)}")
    else:
        ml_tb = sp = tot = None
    def pq(q, o):
        for r in poly:
            if r.get("question") == q and r.get("prices") and o in (r.get("outcomes") or []):
                return (r["prices"][r["outcomes"].index(o)], r["slug"])
        return (None, None)
    hs = mk.get("home_spread")
    home_nick = (picks.get("title", "").split("@")[-1].strip().split() or [""])[-1]
    ml_q = next((r["question"] for r in poly if r.get("type") in ("moneyline", "football_team_full_game_winner")), "")
    tb_ml_poly = pq(ml_q, home_nick)
    if tb_ml_poly[0] is None:
        pus = next((r for r in pm.get("polymarket_us", []) if r.get("type") == "football_team_full_game_winner"), None)
        if pus and pus.get("best_bid") is not None and pus.get("best_ask") is not None:
            mid = (pus["best_bid"] + pus["best_ask"]) / 2
            tb_ml_poly = (mid if pus.get("long_outcome") == home_nick else 1 - mid, pus.get("slug"))
    rows.append(dict(label=f"{mk.get('home')} ML {fmt_odds(mk.get('home_ml'))} / {mk.get('away')} {fmt_odds(mk.get('away_ml'))}",
                     book=implied(mk.get("home_ml")), what=f"{mk.get('home')} win", kalshi=ml_tb and ml_tb["mid"], kt=ml_tb,
                     poly=tb_ml_poly[0], slug=tb_ml_poly[1]))
    sp_poly = pq(f"Spread: {home_nick} ({hs})", home_nick)
    hs_str = f"+{hs}" if (hs is not None and hs > 0) else f"{hs}"
    as_str = f"{-hs}" if (hs is not None and hs > 0) else f"+{abs(hs)}" if hs is not None else "—"
    rows.append(dict(label=f"{mk.get('home')} {hs_str} ({fmt_odds(mk.get('home_spread_price'))}) / {mk.get('away')} {as_str} ({fmt_odds(mk.get('away_spread_price'))})",
                     book=implied(mk.get("home_spread_price")), what=f"{mk.get('home')} {hs_str} covers", kalshi=sp and sp["mid"], kt=sp,
                     poly=sp_poly[0], slug=sp_poly[1]))
    rows.append(dict(label=f"Total {mk.get('total')} (O {fmt_odds(mk.get('over_price'))} / U {fmt_odds(mk.get('under_price'))})",
                     book=implied(mk.get("over_price")), what=f"Over {mk.get('total')}", kalshi=tot and tot["mid"], kt=tot,
                     poly=None, slug=None, poly_note=""))
    return mk, rows


# ---------- HTML ----------
CSS = """
:root{--bg:#f5f4f0;--card:#fff;--tx:#14171c;--mut:#646b75;--rule:#e3e1db;--acc:#0f2d52;--acc2:#1d4f8f;--win:#15803d;--loss:#b42318;--amber:#b45309;--track:#eceae4}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;background:var(--bg);color:var(--tx);font:14.5px/1.5 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-feature-settings:"tnum" 1}
a{color:var(--acc2);text-decoration:underline;text-underline-offset:2px;text-decoration-thickness:1px}
.wrap{max-width:1080px;margin:0 auto;padding:28px 24px 40px}
/* hero */
.hero{background:var(--acc);color:#fff;border-radius:16px;padding:26px 28px 22px;margin-bottom:22px}
.hero .eyebrow{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;opacity:.75;font-weight:600}
.hero h1{margin:6px 0 2px;font-size:30px;font-weight:700;letter-spacing:-.02em;line-height:1.15}
.hero .sub{opacity:.8;font-size:14px}
.facts{display:grid;grid-template-columns:1.5fr 1.1fr 1.2fr .8fr;gap:1px;background:rgba(255,255,255,.18);border-radius:10px;overflow:hidden;margin-top:18px}
.fact{background:var(--acc);padding:10px 14px}.fact small{display:block;font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;opacity:.65;font-weight:600}
.fact b{font-size:16px;font-weight:650}
.hero .meta{margin-top:14px;font-size:12.5px;opacity:.85;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}
.hero .note{color:#fff;opacity:.7;font-size:12px;margin-top:10px}
/* status pills */
.st{display:inline-block;font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:999px;color:#fff;line-height:1.5;vertical-align:1px;white-space:nowrap}
.st-live{background:var(--win)}.st-win{background:var(--win)}.st-loss{background:var(--loss)}.st-stale{background:var(--amber)}.st-closed{background:#475467}.st-open{background:var(--acc2)}
.hero .st-live{background:#22c55e;color:#052e14}
/* sections */
h2{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut);margin:34px 0 12px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:14px;padding:16px 18px;box-shadow:0 1px 2px rgba(16,24,40,.04),0 4px 14px rgba(16,24,40,.04)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
/* slip cards */
.slip{padding:0;overflow:hidden;display:flex;flex-direction:column}
.slip-h{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid var(--rule)}
.tile{width:38px;height:38px;border-radius:10px;background:var(--acc);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:19px;flex:none}
.slip-t{flex:1;min-width:0}.slip-t b{font-size:15.5px}.slip-t div{color:var(--mut);font-size:12.5px}
.odds{font-size:28px;font-weight:800;letter-spacing:-.02em;color:var(--acc);font-variant-numeric:tabular-nums}
.slip-b{padding:6px 18px 16px;flex:1}
.slip.top{grid-column:1/-1;border:2px solid var(--acc);box-shadow:0 2px 4px rgba(16,24,40,.06),0 12px 28px rgba(15,45,82,.12)}
.slip.top .slip-h{background:var(--acc);color:#fff;border-bottom:0;padding:16px 20px}
.slip.top .slip-t div{color:#fff;opacity:.75}.slip.top .tile{background:#fff;color:var(--acc)}
.slip.top .odds{color:#fff;font-size:34px}
.toplabel{display:inline-block;background:#fff;color:var(--acc);font-size:10.5px;font-weight:800;letter-spacing:.12em;padding:3px 9px;border-radius:999px;margin-left:8px;vertical-align:2px}
.slip.top .slip-b{display:grid;grid-template-columns:1.25fr 1fr;gap:4px 28px;padding:10px 20px 18px}
.slip.top .legs-col{grid-column:1}.slip.top .sum-col{grid-column:2;border-left:1px solid var(--rule);padding-left:24px}
.leg{padding:10px 0;border-bottom:1px solid var(--rule)}.leg:last-child{border-bottom:0}
.leg-h{display:flex;justify-content:space-between;gap:10px;align-items:baseline}
.leg-h b{font-size:14px}.price{font-weight:700;font-variant-numeric:tabular-nums;color:var(--acc)}
.leg .p{color:var(--mut);font-size:12px;margin-top:2px}
.qline{margin-top:5px;font-size:11.5px;color:var(--mut);display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
/* bars */
.bars{margin-top:12px}
.bar{display:grid;grid-template-columns:86px 1fr 52px;gap:10px;align-items:center;margin:7px 0;font-size:12px}
.bar .lab{color:var(--mut);font-weight:600;text-transform:uppercase;letter-spacing:.05em;font-size:10.5px}
.bar .val{text-align:right;font-weight:700;font-variant-numeric:tabular-nums;font-size:13px}
.track{position:relative;height:10px;background:var(--track);border-radius:999px;overflow:visible}
.fill{position:absolute;left:0;top:0;bottom:0;border-radius:999px}
.f-model{background:var(--acc)}.f-be{background:#98a2b3}.f-up{background:var(--win)}.f-dn{background:var(--loss)}.f-na{background:transparent}
.mark{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--tx);border-radius:1px}
.scale{font-size:10.5px;color:var(--mut);margin-top:2px;text-align:right}
.mini{position:relative;height:6px;background:var(--track);border-radius:999px;margin-top:7px}
.mini .fill{background:var(--acc)}
.mini .kdot{position:absolute;top:-3px;width:12px;height:12px;border-radius:50%;border:2px solid #fff;margin-left:-6px;box-shadow:0 0 0 1px rgba(0,0,0,.15)}
.legend{font-size:11px;color:var(--mut);display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 0}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.verdict{margin-top:10px;font-size:12.5px;font-weight:600}
.note{color:var(--mut);font-size:12px;margin-top:8px}
/* tables */
.tcard{padding:0;overflow:hidden}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:10px 12px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
th{background:#faf9f6;color:var(--mut);font-weight:700;font-size:10.5px;text-transform:uppercase;letter-spacing:.07em}
tr:last-child td{border-bottom:0}
.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.pos{color:var(--win);font-weight:700}.neg{color:var(--loss);font-weight:700}.warn{color:var(--amber);font-weight:600}.mut{color:var(--mut)}
.win{color:var(--win);font-weight:700}.loss{color:var(--loss);font-weight:700}
.models{font-size:12px;color:var(--mut)}
.tick{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:10.5px;color:var(--mut);white-space:normal;overflow-wrap:anywhere;font-weight:400}
td.num .tick{text-align:right}td.num .st{margin:3px 0}
td{overflow-wrap:break-word}td.models{min-width:150px}table td:first-child{min-width:110px}
table.legs{font-size:12.5px}table.legs td:nth-child(3){min-width:160px}table.legs td:nth-child(6){min-width:140px}table.legs td:nth-child(7){min-width:150px}table.legs td:nth-child(8){min-width:170px}
table.legs .tick{overflow-wrap:break-word}
ul{margin:4px 0;padding-left:18px}li{margin:4px 0}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}.two h2{margin-top:22px}
@media(max-width:760px){.two,.grid,.facts{grid-template-columns:1fr 1fr}.slip.top .slip-b{grid-template-columns:1fr}.slip.top .sum-col{grid-column:1;border-left:0;padding-left:0}}
footer{color:var(--mut);font-size:11.5px;margin:36px 0 0;text-align:center}
@page{margin:10mm;size:letter}
@media print{html{zoom:.8}body{background:#fff;font-size:13px}.wrap{padding:0;max-width:none}.card{box-shadow:none}
 .grid{grid-template-columns:1fr 1fr !important}.two{grid-template-columns:1fr 1fr !important}.facts{grid-template-columns:1.5fr 1.1fr 1.2fr .8fr !important}
 .slip.top .slip-b{grid-template-columns:1.25fr 1fr !important}.slip.top .sum-col{grid-column:2 !important;border-left:1px solid var(--rule) !important;padding-left:24px !important}
 .slip,tr,.hero{break-inside:avoid}h2{break-after:avoid}}
"""

def klink(r, links, text=None):
    ev = r.get("kalshi_event")
    if not ev: return '<span class="mut">no Kalshi market</span>'
    L = links.get(ev, {})
    if not L.get("url"): return f'<span class="mut">Kalshi {e(ev)} (URL unresolved)</span>'
    v = "" if L.get("verified") else ' <span class="warn" title="not verified">?</span>'
    return f'<a href="{e(L["url"])}" target="_blank" rel="noopener">{e(text or "Kalshi")}</a>{v}'

def plink(slug, us_slug=None):
    if not slug: return ""
    s = f'<a href="https://polymarket.com/event/{e(slug)}" target="_blank" rel="noopener">Polymarket</a>'
    if us_slug: s += f' · <a href="https://polymarket.us/event/{e(us_slug)}" target="_blank" rel="noopener">Polymarket US</a>'
    return s

def _clock(iso):
    if not iso: return "—"
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%-I:%M:%S %p ET")

def qpill(q):
    if not q: return ""
    if q.get("result") in ("yes", "no"):
        return f"<span class='st st-{'win' if q['result']=='yes' else 'loss'}'>Settled {'win' if q['result']=='yes' else 'loss'}</span>"
    if q.get("stale"): return "<span class='st st-stale'>Stale</span>"
    if q.get("status") and q["status"] not in ("active", "open"): return f"<span class='st st-closed'>{e(q['status'])}</span>"
    return "<span class='st st-live'>Live</span>"

def qstamp(q):
    """Small status line for one Kalshi row: bid/ask/last, status/settlement, fetched-at or STALE."""
    if not q: return ""
    if q.get("result") in ("yes", "no"):
        st = qpill(q)
    elif q.get("status") and q["status"] not in ("active", "open"):
        st = qpill(q)
    else:
        f2 = lambda x: "—" if x is None else f"{x:.2f}"
        st = (qpill(q) if q.get("stale") else "") + f" bid {f2(q.get('yes_bid'))} / ask {f2(q.get('yes_ask'))} · last {f2(q.get('last'))}"
    when = (f"<span class=warn>as of {e(_clock(q.get('stale_at') or q.get('fetched_at')))}</span>" if q.get("stale")
            else f"{e(_clock(q.get('fetched_at')))}")
    return f"<div class=tick>{st} · {when}</div>"

def bar(label, v, be, kind, scale):
    if v is None:
        return f"<div class=bar><span class=lab>{label}</span><div class=track></div><span class='val mut'>—</span></div>"
    w = max(0.0, min(1.0, v / scale)) * 100; m = max(0.0, min(1.0, be / scale)) * 100 if be is not None else None
    cls = {"model": "f-model", "be": "f-be"}.get(kind) or ("f-up" if be is not None and v >= be else "f-dn")
    mk = f"<span class=mark style='left:calc({m:.1f}% - 1px)' title='break-even'></span>" if m is not None and kind != "be" else ""
    return (f"<div class=bar><span class=lab>{label}</span><div class=track><span class='fill {cls}' style='width:{w:.1f}%'></span>{mk}</div>"
            f"<span class=val>{pct(v)}</span></div>")

def mini(r):
    """per-leg: navy fill = model, black tick = book implied, dot = Kalshi live (green above implied, red below)."""
    mp, ip, kp = r.get("model_p"), r.get("implied"), r.get("kalshi")
    if mp is None and kp is None: return ""
    h = f"<div class=mini><span class=fill style='width:{(mp or 0)*100:.1f}%'></span>"
    if ip is not None: h += f"<span class=mark style='left:calc({ip*100:.1f}% - 1px)'></span>"
    if kp is not None:
        col = "var(--win)" if (ip is not None and kp >= ip) else "var(--loss)"
        h += f"<span class=kdot style='left:{kp*100:.1f}%;background:{col}'></span>"
    return h + "</div>"

def edge_cls(a, b):
    if a is None or b is None: return ""
    return "pos" if a > b else "neg"

def render(run_dir: Path, game: str, verify: bool, live: bool = True):
    tag = game.replace("@", "")
    rd = lambda n, d=None: json.loads((run_dir / n).read_text()) if (run_dir / n).exists() else d
    picks = rd("picks.json"); props = rd(f"props_{tag}.json", {}); pm = rd(f"prediction_markets_{tag}.json", {})
    run = rd("run.json", {}); xp = rd("x_picks.json", [])
    pm_snap = pm; live_err = None
    if live and pm:
        try:
            from nfl_models.live_markets import refresh_snapshot
            pm = refresh_snapshot(pm_snap)
            (run_dir / f"prediction_markets_{tag}_live.json").write_text(json.dumps(pm, indent=1))
            if pm["live_summary"]["kalshi_live"] == 0: live_err = "; ".join(pm["live_summary"]["errors"]) or "no live rows"
        except Exception as ex:
            live_err = str(ex); pm = json.loads(json.dumps(pm_snap))
            for r in pm.get("kalshi", []) + pm.get("polymarket", []): r.update(stale=True, stale_at=r.get("fetched_at") or pm_snap.get("fetched_at"))
    elif pm:
        pm = json.loads(json.dumps(pm_snap))
        for r in pm.get("kalshi", []) + pm.get("polymarket", []): r.update(stale=True, stale_at=r.get("fetched_at") or pm_snap.get("fetched_at"))
    kidx = {r["ticker"]: r for r in pm.get("kalshi", [])}
    legs = build_legs(picks, props, pm, run)
    snap_legs = build_legs(picks, props, pm_snap, run) if pm_snap else {}
    for lid, r in legs.items():
        r["kq"] = kidx.get(r.get("kalshi_ticker")); r["kalshi_snap"] = (snap_legs.get(lid) or {}).get("kalshi")
    mk, glines = game_lines(run, pm, picks)
    events = {}
    for r in legs.values():
        if r.get("kalshi_event"): events[r["kalshi_event"]] = r["kalshi_event"].split("-")[0]
    for g in glines:
        if g.get("kt"): events[g["kt"]["event"]] = g["kt"]["series"]
    links = resolve_kalshi_links(run_dir, events, verify)
    us_slug = None
    try:
        d = dt.date.fromisoformat(pm.get("date"))
        us_slug = f"nfl-{game.split('@')[0].lower()}-{game.split('@')[1].lower()}-{d.isoformat()}"
    except Exception: pass
    pm_at = to_et(pm_snap.get("fetched_at"))
    ls = pm.get("live_summary")
    if ls and not live_err:
        nstale = ls["kalshi_total"] - ls["kalshi_live"] + ls["poly_total"] - ls["poly_live"]
        live_pill = (f"<span class=pill>Live prices fetched <b>{e(_clock(pm.get('fetched_at')))}</b> · Kalshi {ls['kalshi_live']}/{ls['kalshi_total']}"
                     f" · Poly {ls['poly_live']}/{ls['poly_total']} in {ls['seconds']}s{' · <span class=warn>' + str(nstale) + ' stale</span>' if nstale else ''}</span>")
    else:
        live_pill = (f"<span class=pill><b class=warn>Stale prices</b> · snapshot {e(_clock(pm_snap.get('fetched_at')))}"
                     f"{' · live fetch failed: ' + e(live_err[:120]) if live_err else ' · live fetch off'}</span>")
    now = dt.datetime.now(ET).strftime("%a %b %-d, %Y · %-I:%M %p ET")
    H = []
    a = H.append
    a(f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
      f"<title>{e(picks['title'])} — picks</title><style>{CSS}</style></head><body><div class=wrap>")
    # header
    if ls and not live_err:
        live_chip = (f"<span class='st st-live'>Live</span> prices fetched <b>{e(_clock(pm.get('fetched_at')))}</b> · Kalshi {ls['kalshi_live']}/{ls['kalshi_total']}"
                     f" · Polymarket {ls['poly_live']}/{ls['poly_total']} in {ls['seconds']}s" + (f" · <span class='st st-stale'>{nstale} stale</span>" if nstale else ""))
    else:
        live_chip = (f"<span class='st st-stale'>Stale prices</span> snapshot {e(_clock(pm_snap.get('fetched_at')))}"
                     + (f" · live fetch failed: {e(live_err[:120])}" if live_err else " · live fetch off"))
    a(f"<header class=hero><div class=eyebrow>NFL combo · picks dashboard</div><h1>{e(picks['title'])}</h1><div class=sub>{e(picks['subtitle'])}</div>"
      f"<div class=facts><div class=fact><small>Kickoff</small><b>{e(picks['kickoff_et'])}</b></div>"
      f"<div class=fact><small>Line</small><b>{e(mk.get('home'))} {e(mk.get('home_spread'))} · O/U {e(mk.get('total'))}</b></div>"
      f"<div class=fact><small>Moneyline</small><b>{e(mk.get('home'))} {fmt_odds(mk.get('home_ml'))} / {e(mk.get('away'))} {fmt_odds(mk.get('away_ml'))}</b></div>"
      f"<div class=fact><small>Final state</small><b>{e(picks.get('final_state_at'))}</b></div></div>"
      f"<div class=meta><span>{live_chip}</span><span>Book prices {e(props.get('dk_props_fetched','—'))} · pick-time snapshot {e(pm_at)}</span><span>Generated {e(now)}</span></div>"
      f"<div class=note>{e(picks.get('line_note'))}</div></header>")
    # slips
    a("<h2>Slips</h2><div class=legend><span><i style='background:var(--acc)'></i>Leg bar = model chance</span>"
      "<span><i style='background:var(--tx);width:3px'></i>Tick = book implied (leg) / break-even (slip)</span>"
      "<span><i style='background:var(--win);border-radius:50%'></i>Kalshi live above</span><span><i style='background:var(--loss);border-radius:50%'></i>below</span></div>"
      "<div class=grid style='margin-top:12px'>")
    for s in sorted(picks["slips"], key=lambda x: x["id"] != picks.get("top_slip")):
        Ls = [legs[i] for i in s["legs"]]
        d = 1.0; mp = 1.0; kp = 1.0; ks = 1.0
        for r in Ls:
            d *= dec(r["price"]) if r.get("price") is not None else float("nan")
            mp = mp * r["model_p"] if r.get("model_p") is not None else None if mp is None else None
            kp = kp * r["kalshi"] if (kp is not None and r.get("kalshi") is not None) else None
            ks = ks * r["kalshi_snap"] if (ks is not None and r.get("kalshi_snap") is not None) else None
        be = 1 / d
        top = s["id"] == picks.get("top_slip")
        legs_html = ""
        for r in Ls:
            q = r.get("kq")
            legs_html += (f"<div class=leg><div class=leg-h><b>{e(r['label'])}</b><span class=price>{fmt_odds(r.get('price'))}</span></div>"
                          f"<div class=p>model {pct(r.get('model_p'))} · implied {pct(r.get('implied'))} · Kalshi {pct(r.get('kalshi'))} · {klink(r, links)}"
                          f"{(' · ' + plink(r.get('poly_slug'))) if r.get('poly_slug') else ''}</div>{mini(r)}"
                          f"<div class=qline>{qpill(q)}{qstamp(q) if q and not q.get('result') else (('<span class=tick>' + e(_clock(q.get('fetched_at'))) + '</span>') if q else '')}</div></div>")
        vals = [x for x in (be, mp, kp) if x is not None]
        scale = min(1.0, max(0.4, max(vals) * 1.15)) if vals else 1.0
        verdict = ("" if kp is None else (f"<div class='verdict pos'>Kalshi live clears break-even by {(kp-be)*100:.1f} pts</div>" if kp >= be
                   else f"<div class='verdict neg'>Kalshi live is {(be-kp)*100:.1f} pts under break-even</div>"))
        if any((legs[i].get("kq") or {}).get("result") == "no" for i in s["legs"]):
            verdict = "<div class='verdict neg'><span class='st st-loss'>Busted</span> a leg settled as a loss</div>"
        summ = (f"<div class=bars>{bar('Break-even', be, None, 'be', scale)}{bar('Model', mp, be, 'model', scale)}{bar('Kalshi live', kp, be, 'k', scale)}"
                f"{bar('At pick', ks, be, 'k', scale)}<div class=scale>bar scale 0–{scale*100:.0f}% · black tick = break-even</div></div>{verdict}"
                f"<div class=note>{e(s.get('corr'))}</div>")
        a(f"<div class='card slip{' top' if top else ''}'><div class=slip-h><div class=tile>{e(s['id'])}</div>"
          f"<div class=slip-t><b>Slip {e(s['id'])}</b>{'<span class=toplabel>TOP PICK</span>' if top else ''}<div>{e(s['name'])} · {len(Ls)} leg{'s' if len(Ls)!=1 else ''}</div></div>"
          f"<div class=odds>{american(d)}</div></div>"
          f"<div class=slip-b><div class=legs-col>{legs_html}</div><div class=sum-col>{summ}</div></div></div>")
    a("</div><div class=note>Odds are the straight product of the listed prices. All legs are from one game, so a same-game parlay will reprice them. Model and Kalshi columns are leg products, assuming independence.</div>")
    # game lines
    a("<h2>Game lines vs prediction markets</h2><div class='card tcard'><table><tr><th>Line (the sportsbook)</th><th>Outcome priced</th><th class=num>Book implied</th><th class=num>Kalshi (live)</th><th class=num>Polymarket (live)</th><th>Links</th></tr>")
    for g in glines:
        kt = g.get("kt")
        a(f"<tr><td>{e(g['label'])}</td><td>{e(g['what'])}</td><td class=num>{pct(g['book'])}</td><td class=num>{pct(g['kalshi'])}{qstamp(kt)}</td>"
          f"<td class=num>{pct(g['poly']) if g['poly'] is not None else '<span class=mut>' + e(g.get('poly_note','—')) + '</span>'}</td>"
          f"<td>{klink({'kalshi_event': kt and kt['event']}, links)}{(' <span class=tick>' + e(kt['ticker']) + '</span>') if kt else ''}"
          f"{(' · ' + plink(g['slug'], us_slug if 'ML' in g['label'] else None)) if g['slug'] else ''}</td></tr>")
    cons = next((c for c in run.get("consensus", []) if c["game_id"] == picks["game_id"]), None)
    if cons:
        a(f"<tr><td colspan=6 class=models>Model consensus ({cons['n_models']} models): {cons['away_cover_count']} on {e(cons['away'])} +{abs(mk.get('home_spread',0))}, "
          f"{cons['home_cover_count']} on {e(cons['home'])}. Avg P({e(cons['away'])} cover) {pct(1 - cons['avg_p_home_cover'])} vs {pct(cons['implied_away_cover'])} implied. "
          f"Total: {cons['over_count']} over / {cons['under_count']} under, avg P(over) {pct(cons['avg_p_over'])} vs {pct(cons['implied_over'])} implied.</td></tr>")
    a("</table></div>")
    # legs table
    a("<h2>Legs: models vs book vs markets</h2><div class='card tcard'><table class=legs><tr><th>Leg</th><th class=num>Price</th><th>Models (value → P)</th><th class=num>Model</th><th class=num>Implied</th><th class=num>Kalshi live / @ pick</th><th>Markets</th><th>Bear case / note</th></tr>")
    for lid, r in legs.items():
        ms = []
        for src, v, p in r["models"]:
            vv = "" if v is None else (f"{v:.1f}" if isinstance(v, float) and v > 1 else (f"{v:.3f}" if isinstance(v, float) else str(v)))
            ms.append(f"{e(src.replace('x:', ''))} {e(vv)}{' → ' + pct(p, 0) if p is not None else ''}")
        agree = sum(1 for _, _, p in r["models"] if p is not None and r.get("implied") is not None and p > r["implied"])
        nm = sum(1 for _, _, p in r["models"] if p is not None)
        a(f"<tr><td><b>{e(r['label'])}</b>{('<div class=mut style=font-size:11px>hit ' + e(r['hit_rate']) + '</div>') if r.get('hit_rate') else ''}</td>"
          f"<td class=num>{fmt_odds(r.get('price'))}</td><td class=models>{agree}/{nm} above implied<br>{'; '.join(ms)}</td>"
          f"<td class=num><span class='{edge_cls(r.get('model_p'), r.get('implied'))}'>{pct(r.get('model_p'))}</span></td>"
          f"<td class=num>{pct(r.get('implied'))}</td><td class=num>{pct(r.get('kalshi'))}"
          f"<div class=tick>{e(r.get('kalshi_note') or '')}</div>{qstamp(r.get('kq'))}<div class=tick>@ pick {pct(r.get('kalshi_snap'))} ({e(pm_at)})</div></td>"
          f"<td>{klink(r, links)}{('<div class=tick>' + e(r['kalshi_ticker']) + '</div>') if r.get('kalshi_ticker') else ''}"
          f"{('<div>' + plink(r['poly_slug']) + ' ' + pct(r.get('poly')) + '</div>') if r.get('poly_slug') else ''}</td>"
          f"<td class=models>{e(r.get('bear'))}</td></tr>")
    a("</table></div>")
    # X alpha
    if xp:
        a("<h2>X alpha (public reads, 5h sweep)</h2><div class='card tcard'><table><tr><th>Pick</th><th class=num>#</th><th>Accounts (ET)</th><th>Stated edge</th><th>vs model consensus</th></tr>")
        groups = {}
        for p in xp: groups.setdefault(p["pick"], []).append(p)
        for pick, ps in sorted(groups.items(), key=lambda kv: -len({x["account"] for x in kv[1]})):
            who = "<br>".join(f'<a href="{e(x["url"])}" target=_blank rel=noopener>@{e(x["account"])}</a> {e(x["posted_et"])}' for x in ps)
            a(f"<tr><td>{e(pick)}</td><td class=num>{len({x['account'] for x in ps})}</td><td>{who}</td>"
              f"<td class=models>{'<br>'.join(e(x.get('stated_edge','')) for x in ps)}</td><td class=models>{e(ps[0].get('matches_models'))}</td></tr>")
        a("</table></div><div class=note>* = account not in the catalog (low trust). Trend and analyst posts are not model numbers.</div>")
    # cuts/fades + news
    a("<div class=two><div><h2>Cuts</h2><div class=card><ul>")
    for c in picks.get("cuts", []): a(f"<li><b>{e(c['leg'])}</b>: {e(c['why'])}</li>")
    a("</ul></div><h2>Fades / passes</h2><div class=card><ul>")
    for c in picks.get("fades", []): a(f"<li><b>{e(c['leg'])}</b>: {e(c['why'])}</li>")
    a("</ul></div></div><div><h2>Inactives & news</h2><div class=card>")
    for team, lst in picks.get("inactives", {}).items(): a(f"<div><b>{e(team)} inactive:</b> {e(', '.join(lst))}</div>")
    a("<ul>" + "".join(f"<li>{e(n)}</li>" for n in picks.get("news", [])) + "</ul></div></div></div>")
    # sources + caveats
    a("<div class=two><div><h2>Sources used</h2><div class=card><ul>" + "".join(f"<li>{e(s)}</li>" for s in picks.get("sources_used", [])) +
      "</ul></div></div><div><h2>Sources failed / silent</h2><div class=card><ul>" + "".join(f"<li class=mut>{e(s)}</li>" for s in picks.get("sources_failed", [])) + "</ul></div></div></div>")
    a("<h2>Caveats</h2><div class=card><ul>" + "".join(f"<li>{e(c)}</li>" for c in picks.get("caveats", [])) + "</ul></div>")
    nver = sum(1 for v in links.values() if v.get("verified"))
    a(f"<footer>Kalshi links resolved from the public API (kalshi.com/markets/&lt;series&gt;/&lt;series-title&gt;/&lt;event&gt;); {nver}/{len(links)} verified by headless page load. "
      f"A <span class=warn>?</span> means not verified. Analysis only. No bets, no posts. Rendered by nfl_models.dashboard.</footer></div></body></html>")
    return "".join(H), legs, links

def to_pdf(html_path: Path, pdf_path: Path):
    if not CHROME: return False
    subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()], capture_output=True, timeout=90)
    return pdf_path.exists() and pdf_path.stat().st_size > 0

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir"); ap.add_argument("--game", default="CAR@TB")
    ap.add_argument("--verify-links", action="store_true"); ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--copy-to", default=None)
    ap.add_argument("--no-live", action="store_true", help="skip the live re-price (prices then shown as STALE)")
    a = ap.parse_args(argv)
    rd = Path(a.run_dir)
    t0 = time.time()
    doc, legs, links = render(rd, a.game, a.verify_links, not a.no_live)
    out = rd / "dashboard.html"; out.write_text(doc)
    print(f"wrote {out} ({len(doc)//1024} KB) in {time.time()-t0:.1f}s")
    if a.pdf: print("pdf:", to_pdf(out, rd / "dashboard.pdf") and rd / "dashboard.pdf")
    if a.copy_to:
        dst = Path(a.copy_to); dst.mkdir(parents=True, exist_ok=True)
        name = f"nfl-{rd.name}-{a.game.replace('@','')}"
        shutil.copy(out, dst / f"{name}.html")
        if (rd / "dashboard.pdf").exists(): shutil.copy(rd / "dashboard.pdf", dst / f"{name}.pdf")
        print("copied to", dst / f"{name}.html")
    for lid, r in legs.items():
        L = links.get(r.get("kalshi_event") or "", {})
        q = r.get("kq") or {}
        print(f"  {lid:14s} kalshi_live={pct(r.get('kalshi'))} snap={pct(r.get('kalshi_snap'))} status={q.get('status')}/{q.get('result')} stale={q.get('stale')} ticker={r.get('kalshi_ticker')} url={L.get('url')} verified={L.get('verified')}")

if __name__ == "__main__":
    main()
