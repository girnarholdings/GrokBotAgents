from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, html_to_text, now_iso, team

URL = "https://www.oddsshark.com/nfl/computer-picks"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        t = html_to_text(get(URL, cache_dir=cache_dir, cache_key="oddsshark"))
    except Exception as e:
        return SourceResult("oddsshark", False, "scrape", ts, error=str(e))
    games = []
    # Predicted Score|CHI|CHI|25.89|@|...|28.81|DET|DET
    pat = re.compile(
        r"Predicted Score\|([A-Z]{2,3})\|[A-Z]{2,3}\|(\d+\.\d+)\|@\|[^|]*\|(\d+\.\d+)\|([A-Z]{2,3})\|[A-Z]{2,3}\|"
    )
    seen = set()
    for m in pat.finditer(t):
        away, home = team(m.group(1)), team(m.group(4))
        gid = game_id(away, home)
        if gid in seen:
            continue
        seen.add(gid)
        a, h = float(m.group(2)), float(m.group(3))
        games.append(GameProjection(
            source="oddsshark", fetched_at=ts, game_id=gid, home=home, away=away,
            spread_proj=h - a, total_proj=a + h,
        ))
    return SourceResult("oddsshark", bool(games), "scrape", ts, games=games,
                        error=None if games else "no games parsed", notes=f"{len(games)} games")
