from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, PlayerProp, SourceResult
from nfl_models.fetchers.util import extract_json_objects, game_id, html_to_text, now_iso, team

GAMES_URL = "https://davidsasser.com/nfl"
PROPS_URL = "https://davidsasser.com/nfl/props"

MARKET_MAP = {
    "passing_yards": "pass_yds",
    "rushing_yards": "rush_yds",
    "receiving_yards": "rec_yds",
    "receptions": "receptions",
    "pass_attempts": "pass_att",
    "rush_attempts": "rush_att",
}


def _parse_games(html: str, ts: str) -> list[GameProjection]:
    t = html_to_text(html)
    games = []
    # Projected score|CHI|Chicago Bears|8–4|Projected score|22|.|5|at|DET|...|26|.|3|36.6%|Win probability|Tie|2.4%|61.0%|Projected margin|DET −3.8
    pat = re.compile(
        r"Projected score\|([A-Z]{2,3})\|[^|]+\|[^|]+\|Projected score\|(\d+)\|\.\|(\d+)\|at\|([A-Z]{2,3})\|[^|]+\|[^|]+\|Projected score\|(\d+)\|\.\|(\d+)\|"
        r"([0-9.]+)%\|Win probability\|Tie\|([0-9.]+)%\|([0-9.]+)%\|Projected margin\|"
    )
    for m in pat.finditer(t):
        away, a1, a2, home, h1, h2, awp, tie, hwp = m.groups()
        away, home = team(away), team(home)
        a = float(f"{a1}.{a2}"); h = float(f"{h1}.{h2}")
        games.append(GameProjection(
            source="sasser", fetched_at=ts, game_id=game_id(away, home),
            home=home, away=away, spread_proj=h - a, total_proj=a + h,
            home_win_prob=float(hwp) / 100.0,
            notes=f"away_win={awp}% tie={tie}%",
        ))
    return games


def _parse_props(html: str, ts: str) -> list[PlayerProp]:
    blob = html.replace('\\"', '"')
    raw = extract_json_objects(blob, r'\{"id":"20\d{2}_\d{2}_[A-Z]{2,3}_[A-Z]{2,3}:')
    seen = {}
    for o in raw:
        if "projection" in o and "market" in o:
            seen[o.get("id") or (o["name"], o["market"], o.get("gameId"))] = o
    props = []
    for o in seen.values():
        mkt = MARKET_MAP.get(o.get("market") or "")
        if not mkt:
            continue
        away, home = team(o.get("away") or ""), team(o.get("home") or "")
        hist = o.get("history") or {}
        props.append(PlayerProp(
            source="sasser", fetched_at=ts,
            game_id=game_id(away, home),
            player=o.get("name") or "",
            team=team(o.get("team") or "") or o.get("team") or "",
            market=mkt,
            projection=o.get("projection"),
            line=o.get("line"),
            lower=o.get("lower"),
            upper=o.get("upper"),
            over_odds=_odds(o.get("overOdds")),
            under_odds=_odds(o.get("underOdds")),
            hit_over=hist.get("over"),
            hit_n=hist.get("comparisons"),
        ))
    return props


def _odds(v):
    if v is None:
        return None
    try:
        return int(str(v).replace("−", "-").replace("+", "") and (
            int(str(v).replace("−", "-")) if str(v).replace("−", "-").lstrip("+-").isdigit() else None
        ))
    except Exception:
        from nfl_models.fetchers.util import american_int
        return american_int(v)


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    games, props, err = [], [], None
    try:
        games = _parse_games(get(GAMES_URL, cache_dir=cache_dir, cache_key="sasser_games"), ts)
    except Exception as e:
        err = f"games: {e}"
    try:
        props = _parse_props(get(PROPS_URL, cache_dir=cache_dir, cache_key="sasser_props"), ts)
    except Exception as e:
        err = (err + "; " if err else "") + f"props: {e}"
    ok = bool(games or props)
    return SourceResult("sasser", ok, "scrape", ts, games=games, props=props, error=err,
                        notes=f"{len(games)} games, {len(props)} props")
