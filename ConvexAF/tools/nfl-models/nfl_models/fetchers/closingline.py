from __future__ import annotations

import math
import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, PlayerProp, SourceResult
from nfl_models.fetchers.util import extract_json_objects, game_id, html_to_text, now_iso, team

GAMES_URL = "https://closingline.us/nfl"
PLAYERS_URL = "https://closingline.us/players"


def _parse_games(html: str, ts: str) -> list[GameProjection]:
    t = html_to_text(html)
    # CHI|Bears|8-2|Caleb Williams|39%|mkt|52%|+3.0|mkt|−1.5|O|49.0|mkt|55.5|...
    # DET|Lions|...|61%|mkt|48%|−3.0|mkt|+1.5|U|49.0|mkt|55.5
    # Parse pairs of team rows after a kickoff header is messy; use the home/away
    # pattern: away row has +spread for dog or - for fav, then home row with opposite.
    rows = re.findall(
        r"\|([A-Z]{2,3})\|[A-Za-z .']+\|[^|]+\|[^|]+\|(\d+)%\|mkt\|(\d+)%\|([+−–-]\d+(?:\.\d+)?)\|mkt\|([+−–-]\d+(?:\.\d+)?)\|[OU]\|(\d+(?:\.\d+)?)\|mkt\|(\d+(?:\.\d+)?)",
        t,
    )
    games = []
    i = 0
    def num(s):
        return float(str(s).replace("−", "-").replace("–", "-"))
    # rows come as away then home
    while i + 1 < len(rows):
        a, h = rows[i], rows[i + 1]
        away, home = team(a[0]), team(h[0])
        # h[3] is model line for home (negative if home favored)
        games.append(GameProjection(
            source="closingline", fetched_at=ts, game_id=game_id(away, home),
            home=home, away=away,
            spread_proj=-num(h[3]) if False else num(h[3]) * -1 if False else -num(h[3]) if str(h[3]).startswith(("+", "−", "-")) and False else None,
            total_proj=float(a[5]),
            home_win_prob=int(h[1]) / 100.0,
            notes=f"cl_line_home_row={h[3]} market={h[4]} total_mkt={a[6]} away_win={a[1]}%",
            raw={"away": a, "home": h},
        ))
        # spread_proj: model line is stored as away's +3.0 meaning away is +3 (home favored by 3)
        # Home margin = -away_model_line if away row shows the dog, or -home_model_line wait.
        # Away row: +3.0 means CL projects away +3, i.e. home by 3, spread_proj = +3? 
        # If away is +3.0, home is favored by 3, spread_proj (home margin) = +3.0 = -away_line.
        games[-1].spread_proj = -num(h[3])  # home row -3.0 => home favored by 3
        i += 2
    return games


def _parse_players(html: str, ts: str) -> list[PlayerProp]:
    blob = html.replace('\\"', '"')
    raw = extract_json_objects(blob, r'\{"team":"[A-Z]{2,3}","player":')
    props = []
    for o in raw:
        g = o.get("game") or ""
        if "@" not in g:
            continue
        away, home = g.split("@", 1)
        gid = game_id(away, home)
        tm = team(o.get("team") or "") or o.get("team")
        name = o.get("player") or ""
        rec_td = o.get("rec_td") or 0
        rush_td = o.get("rush_td") or 0
        lam = rec_td + rush_td
        common = dict(source="closingline", fetched_at=ts, game_id=gid, player=name, team=tm)
        def _add(market, mean, p50=None, extra=""):
            if not mean:
                return
            note = extra
            if p50 is not None:
                note = (note + "; " if note else "") + f"CL p50={p50}"
            props.append(PlayerProp(**common, market=market, projection=mean,
                                    notes=note))
        # Use means as the projection (QB rush p50s are often unusable, e.g. Allen p50=7 vs mean=25.6).
        _add("pass_yds", o.get("pass_yds"), o.get("pass_p50"))
        _add("rush_yds", o.get("rush_yds"), o.get("rush_p50"))
        _add("rec_yds", o.get("rec_yds"), o.get("rec_p50"))
        _add("receptions", o.get("rec"))
        _add("pass_att", o.get("att"))
        _add("pass_td", o.get("pass_td"))
        if lam > 0:
            props.append(PlayerProp(**common, market="atd", projection=lam,
                                    prob=1 - math.exp(-lam)))
    return props


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    games, props, err = [], [], None
    try:
        games = _parse_games(get(GAMES_URL, cache_dir=cache_dir, cache_key="cl_games"), ts)
    except Exception as e:
        err = f"games: {e}"
    try:
        props = _parse_players(get(PLAYERS_URL, cache_dir=cache_dir, cache_key="cl_players"), ts)
    except Exception as e:
        err = (err + "; " if err else "") + f"players: {e}"
    return SourceResult("closingline", bool(games or props), "scrape", ts,
                        games=games, props=props, error=err,
                        notes=f"{len(games)} games, {len(props)} props")
