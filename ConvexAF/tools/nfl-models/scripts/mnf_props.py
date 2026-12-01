#!/usr/bin/env python3
"""Single-game props + game consensus with Kalshi/Polymarket comparison (generic; added 2026-11-30)."""
from __future__ import annotations
import json, sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from nfl_models.consensus import implied, no_vig
from nfl_models import prediction_markets as pm

ET = ZoneInfo("America/New_York")
ROOT = Path("/workspace/nfl-models")

def et(iso):
    if not iso: return "?"
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%-I:%M %p ET")

def main(date, gid):
    run = json.loads((ROOT / "runs" / date / "run.json").read_text())
    a, h = gid.split("@")
    pmd = json.loads((ROOT / "runs" / date / f"prediction_markets_{a}{h}.json").read_text())
    krows = [r for r in pmd["kalshi"] if not r.get("error")]
    src_ts = {s["source"]: s["fetched_at"] for s in run["sources"]}
    out = {"date": date, "game": gid, "dk_props_fetched": et(src_ts.get("rotowire_dk")),
           "pm_fetched": et(pmd["fetched_at"]), "props": []}
    for p in run["props"]:
        if p["game_id"] != gid: continue
        mkt = p["market"]
        vals = []
        for m in p["models"]:
            v = m.get("p_yes") if mkt in ("atd", "first_td") else m.get("projection")
            vals.append({"source": m["source"], "value": v, "p": m.get("p_yes") if mkt in ("atd","first_td") else m.get("p_over")})
        row = {k: p.get(k) for k in ("player", "team", "market", "line", "over_odds", "under_odds", "n_models", "n_over", "n_under", "avg_p_over", "avg_p_yes", "implied_over", "implied_under", "hit_rate")}
        row["models"] = vals
        if mkt in ("atd", "first_td"):
            kp, ref, note = pm.kalshi_prob(krows, mkt, p["player"])
            row["kalshi_yes"], row["kalshi_note"] = kp, note
        elif p.get("line") is not None:
            kp, ref, note = pm.kalshi_prob(krows, mkt, p["player"], p["line"], "over")
            row["kalshi_over"], row["kalshi_note"] = kp, note
        if p.get("over_odds") and p.get("under_odds"):
            row["novig_over"] = no_vig(p["over_odds"], p["under_odds"])[0]
        out["props"].append(row)
    (ROOT / "runs" / date / f"props_{a}{h}.json").write_text(json.dumps(out, indent=1, default=str))
    return out

if __name__ == "__main__":
    o = main(sys.argv[1], sys.argv[2])
    print("DK props fetched", o["dk_props_fetched"], "| markets fetched", o["pm_fetched"])
    for r in sorted(o["props"], key=lambda r: (r["market"], r["player"])):
        if r.get("over_odds") is None: continue
        mv = "; ".join(f"{m['source'].replace('x:','')}:{(m['value'] if m['value'] is not None else 0):.3g}" for m in r["models"])
        if r["market"] in ("atd", "first_td"):
            print(f"{r['market']:9} {r['player']:20} DK {r['over_odds']:+} imp {implied(r['over_odds']):.3f} | n={r['n_models']} avgP={r['avg_p_yes'] or 0:.3f} | K={r.get('kalshi_yes')} | {mv}")
        else:
            print(f"{r['market']:10} {r['player']:20} {r['line']} O{r['over_odds']:+}/U{r['under_odds'] or 0:+} nvO={r.get('novig_over') or 0:.3f} | {r['n_over']}o/{r['n_under']}u avgPo={r['avg_p_over'] or 0:.3f} | K_o={None if r.get('kalshi_over') is None else round(r['kalshi_over'],3)} ({r.get('kalshi_note')}) | hit {r['hit_rate']} | {mv}")
