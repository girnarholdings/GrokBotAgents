from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import PlayerProp, SourceResult
from nfl_models.fetchers.util import american_int, extract_json_objects, game_id, now_iso, team

URL = "https://www.rotowire.com/betting/nfl/player-props.php"

MARKET = {
    "passyds": "pass_yds",
    "rushyds": "rush_yds",
    "recyds": "rec_yds",
    "recs": "receptions",
    "anytd": "atd",
    "firsttd": "first_td",
    "comp": "pass_cmp",
    "passatt": "pass_att",
    "passtd": "pass_td",
    "intsthrown": "pass_int",
    "kickpts": "kick_pts",
    "longrush": "long_rush",
    "rushrec": "rush_rec_yds",
    "lasttd": "last_td",
    "twotd": "two_td",
    "threetd": "three_td",
    "fgm": "fg",
    "xpm": "xp",
}


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        html = get(URL, timeout=60, cache_dir=cache_dir, cache_key="rw_props")
    except Exception as e:
        return SourceResult("rotowire_dk", False, "scrape", ts, error=str(e))
    objs = extract_json_objects(html, r'\{"gameID":"\d+"')
    # Map gameID -> teams seen
    teams_by_gid = {}
    bundled = {}
    for o in objs:
        name, tm = o.get("name"), team(o.get("team") or "") or o.get("team")
        if not name or not tm:
            continue
        key = (o.get("gameID"), name, tm)
        d = bundled.setdefault(key, {"name": name, "team": tm, "gameID": o.get("gameID")})
        teams_by_gid.setdefault(o.get("gameID"), set()).add(tm)
        for k, v in o.items():
            if k.startswith("draftkings_") and v not in (None, ""):
                d[k[11:]] = v
    # Infer game_id from the two teams on a gameID
    gid_map = {}
    for gid, tms in teams_by_gid.items():
        # We don't know home/away here; leave as sorted join and fix later if needed.
        # Try common Thanksgiving / slate by just storing TEAM pairing unsorted.
        gid_map[gid] = tms
    props = []
    for (gid, name, tm), d in bundled.items():
        tms = gid_map.get(gid) or {tm}
        # game_id unknown orientation — use "??@??" unless exactly 2 teams; caller may remap.
        if len(tms) == 2:
            a, b = sorted(tms)
            gid_s = f"{a}/{b}"  # unordered until merged with market slate
        else:
            gid_s = f"?@{tm}"
        for src_m, mkt in MARKET.items():
            if src_m not in d:
                continue
            if mkt in ("atd", "first_td"):
                props.append(PlayerProp(
                    source="rotowire_dk", fetched_at=ts, game_id=gid_s,
                    player=name, team=tm, market=mkt,
                    over_odds=american_int(d[src_m]),
                    notes="DK price via RotoWire",
                ))
            else:
                props.append(PlayerProp(
                    source="rotowire_dk", fetched_at=ts, game_id=gid_s,
                    player=name, team=tm, market=mkt,
                    line=float(d[src_m]) if d[src_m] not in (None, "") else None,
                    over_odds=american_int(d.get(src_m + "Over")),
                    under_odds=american_int(d.get(src_m + "Under")),
                    notes="DK price via RotoWire",
                ))
    return SourceResult("rotowire_dk", bool(props), "scrape", ts, props=props,
                        error=None if props else "no DK props parsed",
                        notes=f"{len(props)} prop rows, {len(gid_map)} games")
