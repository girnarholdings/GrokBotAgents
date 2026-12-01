"""Sam's Models (Sam the Model Man) NFL board.

Board: https://samthemodelman.smmodel.workers.dev/nfl/
Each game block: away name | record | score ... home name | record | score ...
Vegas line | <team> <line> | Model line | <team> <line> | Model pick | <team> <line> (<edge>)
Props / first-TD pages are members-only (checked 2026-11-30).
Site note on every game page: tested vs closing lines on 1,171 games since 2022,
"this model tracks the market rather than beating it."
"""
from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, now_iso, team, html_to_text

URL = "https://samthemodelman.smmodel.workers.dev/nfl/"

BLOCK = re.compile(
    r"\|([A-Z][A-Za-z .']+?)\|(\d+-\d+(?:-\d+)?)\|([\d.]+)\|"
    r"([A-Z][A-Za-z .']+?)\|(\d+-\d+(?:-\d+)?)\|([\d.]+)\|"
    r"Vegas line\|([^|]+)\|Model line\|([^|]+)\|Model pick\|([^|]+)\|"
)


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    games, err = [], None
    try:
        html = get(URL, cache_dir=cache_dir, cache_key="sams_nfl_board")
        t = html_to_text(html)
        for m in BLOCK.finditer(t):
            away_n, _, away_s, home_n, _, home_s, vegas, model_line, pick = m.groups()
            away, home = team(away_n), team(home_n)
            if not away or not home:
                continue
            a, h = float(away_s), float(home_s)
            games.append(GameProjection(
                source="sams_models", fetched_at=ts, game_id=game_id(away, home), home=home, away=away,
                spread_proj=round(h - a, 2), total_proj=round(a + h, 2),
                notes=f"proj {away} {a} - {home} {h}; Vegas(first seen) {vegas.strip()}; model {model_line.strip()}; pick {pick.strip()}",
                raw={"vegas_first_seen": vegas.strip(), "model_line": model_line.strip(), "pick": pick.strip()},
            ))
        if not games:
            err = "no game blocks parsed"
    except Exception as e:
        err = str(e)
    return SourceResult("sams_models", bool(games), "scrape", ts, games=games, error=err,
                        notes=f"{len(games)} games (props/first-TD members-only)")
