from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

from nfl_models.fetchers import FETCHERS
from nfl_models.schema import to_dict
from nfl_models.consensus import game_consensus, merge_markets, prop_consensus
from nfl_models.slips import build_parlays, rank_game_legs, rank_prop_legs
from nfl_models.report import render_markdown

ROOT = Path(__file__).resolve().parents[1]


def run(date: str, only: list[str] | None = None, cache: bool = False) -> Path:
    outdir = ROOT / "runs" / date
    outdir.mkdir(parents=True, exist_ok=True)
    cache_dir = outdir / "cache" if cache else None
    results = []
    for name, mode, fn in FETCHERS:
        if only and name not in only:
            continue
        print(f"fetch {name} ({mode})...", flush=True)
        try:
            r = fn(date, cache_dir=cache_dir)
        except Exception as e:
            from nfl_models.schema import SourceResult
            from nfl_models.fetchers.util import now_iso
            r = SourceResult(name, False, mode, now_iso(), error=f"{e}\n{traceback.format_exc()}")
        print(f"  -> ok={r.ok} games={len(r.games)} props={len(r.props)} markets={len(r.markets)} err={r.error}", flush=True)
        extras = getattr(r, "extra_results", None)
        results.append(r)
        if extras:
            for er in extras:
                print(f"  -> probe {er.source}: ok={er.ok} err={er.error}", flush=True)
                results.append(er)
    markets = merge_markets(results)
    # Prediction-market prices (Kalshi / Polymarket) for today's ESPN slate (added 2026-11-30)
    pm = {}
    try:
        from nfl_models import prediction_markets as _pm
        slate = {g.game_id for r in results if r.source == "espn_fpi" and r.ok for g in r.games}
        for gid in sorted(slate):
            a, h = gid.split("@", 1)
            print(f"fetch prediction markets {gid}...", flush=True)
            d = _pm.write(date, a, h, outdir)
            pm[gid] = {"fetched_at": d["fetched_at"],
                       "kalshi_rows": len([x for x in d["kalshi"] if not x.get("error")]),
                       "polymarket_rows": len([x for x in d["polymarket"] if not x.get("error")])}
    except Exception as e:
        print(f"  prediction markets failed: {e}", flush=True)
    cons = game_consensus(results, markets)
    props = prop_consensus(results, markets)
    game_legs = rank_game_legs(cons)
    prop_legs = rank_prop_legs(props)
    parlays = build_parlays(game_legs, prop_legs)
    payload = {
        "date": date,
        "sources": [r.to_dict() for r in results],
        "markets": markets,
        "consensus": cons,
        "props": props,
        "game_legs": game_legs,
        "prop_legs": prop_legs,
        "parlays": parlays,
        "prediction_markets": pm,
    }
    (outdir / "run.json").write_text(json.dumps(payload, indent=2, default=str))
    md = render_markdown(date, results, cons, props, game_legs, prop_legs, parlays, notes={})
    (outdir / "report.md").write_text(md)
    print(f"wrote {outdir / 'run.json'} and {outdir / 'report.md'}")
    return outdir


def main(argv=None):
    p = argparse.ArgumentParser(prog="nfl_models")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="Fetch sources, build consensus, write a report")
    r.add_argument("--date", required=True, help="YYYY-MM-DD (slate date in US/Eastern)")
    r.add_argument("--only", nargs="*", help="Restrict to these fetcher names")
    r.add_argument("--cache", action="store_true", help="Cache raw HTTP in runs/<date>/cache")
    args = p.parse_args(argv)
    if args.cmd == "run":
        run(args.date, only=args.only, cache=args.cache)


if __name__ == "__main__":
    main()
