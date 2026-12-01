from __future__ import annotations

import json
from pathlib import Path

from nfl_models.http import get_json
from nfl_models.schema import PlayerProp, SourceResult
from nfl_models.fetchers.util import now_iso

# ESPN FFL team IDs
TEAM = {
    1: "ATL", 2: "BUF", 3: "CHI", 4: "CIN", 5: "CLE", 6: "DAL", 7: "DEN",
    8: "DET", 9: "GB", 10: "TEN", 11: "IND", 12: "KC", 13: "LV", 14: "LAR",
    15: "MIA", 16: "MIN", 17: "NE", 18: "NO", 19: "NYG", 20: "NYJ", 21: "PHI",
    22: "ARI", 23: "PIT", 24: "LAC", 25: "SF", 26: "SEA", 27: "TB", 28: "WAS",
    29: "CAR", 30: "JAX", 33: "BAL", 34: "HOU",
}

# statSourceId=1 projections; scoring period stats
STAT = {
    0: "pass_att",
    1: "pass_cmp",
    3: "pass_yds",
    4: "pass_td",
    20: "pass_int",
    23: "rush_att",
    24: "rush_yds",
    25: "rush_td",
    42: "rec_yds",
    43: "rec_td",
    53: "receptions",
    80: "fg",
    86: "xp",
}

URL = (
    "https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/{year}"
    "/segments/0/leaguedefaults/3?view=kona_player_info&scoringPeriodId={week}"
)


def _week_for(date: str) -> int:
    # 2026 regular season week 1 starts 2026-09-10. Thanksgiving 2026-11-26 = week 12.
    from datetime import date as d
    y, m, dd = map(int, date.split("-"))
    # ESPN week estimate from kickoff Thursday of week 1 (Sep 10, 2026)
    start = d(y, 9, 10)
    delta = (d(y, m, dd) - start).days
    week = 1 + max(0, delta) // 7
    return min(max(week, 1), 18)


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    year = int(date.split("-")[0])
    week = _week_for(date)
    filt = {
        "players": {
            "filterStatsForCurrentSeasonScoringPeriodId": {"value": [week]},
            "filterStatsForSourceIds": {"value": [1]},
            "filterSlotIds": {"value": [0, 2, 3, 4, 5, 6, 16, 17, 23]},
            "sortPercOwned": {"sortPriority": 1, "sortAsc": False},
            "limit": 250,
        }
    }
    headers = {"X-Fantasy-Filter": json.dumps(filt)}
    try:
        data = get_json(
            URL.format(year=year, week=week),
            headers=headers,
            cache_dir=cache_dir,
            cache_key=f"espn_proj_{year}_{week}",
            timeout=60,
        )
    except Exception as e:
        return SourceResult("espn_proj", False, "api", ts, error=str(e))

    props = []
    for pl in data.get("players") or []:
        p = pl.get("player") or pl
        name = (p.get("fullName") or "").strip()
        tid = p.get("proTeamId")
        team = TEAM.get(tid) or ""
        if not name:
            continue
        stats = {}
        for st in p.get("stats") or []:
            if st.get("scoringPeriodId") == week and st.get("statSourceId") == 1:
                stats = {int(k): v for k, v in (st.get("stats") or {}).items()}
                break
        if not stats:
            continue
        mapped = {}
        for sid, mkt in STAT.items():
            if sid in stats:
                mapped[mkt] = float(stats[sid])
        if "fg" in mapped or "xp" in mapped:
            mapped["kick_pts"] = 3.0 * mapped.get("fg", 0.0) + mapped.get("xp", 0.0)
        # anytime TD expectation from rush+rec+pass TDs
        xtd = mapped.get("rush_td", 0.0) + mapped.get("rec_td", 0.0)
        if mapped.get("pass_td"):
            # QB rushing TDs already in rush_td; passing TDs are not ATD for the QB often but can be
            pass
        if xtd:
            import math
            mapped_prob = 1 - math.exp(-xtd)
        else:
            mapped_prob = None
        gid = ""  # filled later if slate known; leave blank, consensus keys by player+market too? needs game_id
        # store team only; a post-pass will attach game_id from markets
        for mkt, val in mapped.items():
            if mkt in ("rush_td", "rec_td", "fg", "xp"):
                continue
            props.append(PlayerProp(
                source="espn_proj", fetched_at=ts, game_id=gid,
                player=name, team=team, market=mkt, projection=val,
                notes=f"ESPN week {week} fantasy projections",
            ))
        if mapped_prob is not None:
            props.append(PlayerProp(
                source="espn_proj", fetched_at=ts, game_id=gid,
                player=name, team=team, market="atd", prob=mapped_prob,
                projection=xtd,
                notes=f"P(ATD)=1-exp(-{xtd:.3f}) from ESPN rush+rec TD",
            ))
    return SourceResult(
        "espn_proj", bool(props), "api", ts, props=props,
        error=None if props else "no ESPN projections parsed",
        notes=f"{len(props)} prop rows, week={week}",
    )
