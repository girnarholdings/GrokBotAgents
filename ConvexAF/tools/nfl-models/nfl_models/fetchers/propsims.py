from __future__ import annotations

import csv
import io
import math
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import PlayerProp, SourceResult
from nfl_models.fetchers.util import game_id, now_iso, team as team_ab

CSV_URL = "https://propsims.com/api/download/model_prop_projections.csv"

MARKET = {
    "pass_yd": "pass_yds",
    "rush_yd": "rush_yds",
    "rec_yd": "rec_yds",
    "rec": "receptions",
    "pass_att": "pass_att",
    "pass_td": "pass_td",
    "ints": "pass_int",
    "rush_att": "rush_att",
    "rush_rec_yd": "rush_rec_yds",
    "anytime_td": "atd",
}


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        raw = get(CSV_URL, timeout=40, cache_dir=cache_dir, cache_key="propsims_proj_csv")
    except Exception as e:
        return SourceResult("propsims", False, "api", ts, error=str(e))
    rows = list(csv.DictReader(io.StringIO(raw)))
    props = []
    for r in rows:
        tm = team_ab(r.get("team") or "") or (r.get("team") or "")
        opp = team_ab(r.get("opp") or "") or (r.get("opp") or "")
        # CSV has team + opp but not home/away; leave unordered and remap later
        if tm and opp:
            a, b = sorted([tm, opp])
            gid = f"{a}/{b}"
        else:
            gid = ""
        mkt = MARKET.get(r.get("stat") or "")
        if not mkt:
            continue
        try:
            mean = float(r["mean"]) if r.get("mean") not in (None, "") else None
            med = float(r["median"]) if r.get("median") not in (None, "") else None
            p10 = float(r["p10"]) if r.get("p10") not in (None, "") else None
            p90 = float(r["p90"]) if r.get("p90") not in (None, "") else None
        except (TypeError, ValueError):
            continue
        if mkt == "atd":
            # mean is expected TD count
            prob = (1 - math.exp(-mean)) if mean is not None else None
            props.append(PlayerProp(
                source="propsims", fetched_at=ts, game_id=gid,
                player=r.get("player") or "", team=tm, market="atd",
                projection=mean, prob=prob, lower=p10, upper=p90,
                notes=f"PropSims 10k-sim E[TD]={mean}; median={med}",
            ))
        else:
            props.append(PlayerProp(
                source="propsims", fetched_at=ts, game_id=gid,
                player=r.get("player") or "", team=tm, market=mkt,
                projection=med if med is not None else mean,
                lower=p10, upper=p90,
                notes=f"PropSims median; mean={mean}",
            ))
    return SourceResult(
        "propsims", bool(props), "api", ts, props=props,
        error=None if props else "empty CSV",
        notes=f"{len(props)} prop rows from model_prop_projections.csv",
    )
