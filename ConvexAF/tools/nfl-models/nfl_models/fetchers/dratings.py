from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, html_to_text, now_iso, team

URL = "https://www.dratings.com/predictor/nfl-football-predictions/"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        t = html_to_text(get(URL, cache_dir=cache_dir, cache_key="dratings"))
    except Exception as e:
        return SourceResult("dratings", False, "scrape", ts, error=str(e))
    games = []
    # 11/26/2026|06:00 PM|Chicago Bears|(10-2)|Detroit Lions|(10-2)|Caleb Williams|Jared Goff|49.7%|50.3%|...|27.5|27.6|55.1|
    pat = re.compile(
        r"(\d{2}/\d{2}/\d{4})\|\d{2}:\d{2} [AP]M\|([^|(]+)\|\([^)]+\)\|([^|(]+)\|\([^)]+\)\|[^|]+\|[^|]+\|"
        r"([0-9.]+)%\|([0-9.]+)%\|.*?\|([0-9.]+)\|([0-9.]+)\|([0-9.]+)\|o"
    )
    for m in pat.finditer(t):
        away, home = team(m.group(2)), team(m.group(3))
        awp, hwp = float(m.group(4)) / 100, float(m.group(5)) / 100
        a, h, tot = float(m.group(6)), float(m.group(7)), float(m.group(8))
        games.append(GameProjection(
            source="dratings", fetched_at=ts, game_id=game_id(away, home),
            home=home, away=away, spread_proj=h - a, total_proj=tot,
            home_win_prob=hwp, notes=f"date={m.group(1)} away_win={awp:.1%}",
        ))
    return SourceResult("dratings", bool(games), "scrape", ts, games=games,
                        error=None if games else "no games parsed",
                        notes=f"{len(games)} games")
