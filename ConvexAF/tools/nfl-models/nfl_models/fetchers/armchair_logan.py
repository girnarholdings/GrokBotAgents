"""Armchair Logan Film Room. Public JSON at /api/state?check=<ts>."""
from __future__ import annotations

import time
from pathlib import Path

from nfl_models.http import get_json
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, now_iso, team

URL = "https://football.armchairlogan.workers.dev/api/state?check={ts}"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        data = get_json(URL.format(ts=int(time.time() * 1000)), cache_dir=cache_dir, cache_key="armchair_state")
    except Exception as e:
        return SourceResult("armchair_logan", False, "api", ts, error=str(e))
    games = []
    for g in data.get("games") or []:
        c = g.get("consensus") or {}
        if not c or c.get("away_score") is None:
            continue
        away, home = team(g["away"]), team(g["home"])
        margin = c.get("margin")
        # margin is home_score - away_score
        if margin is None and c.get("home_score") is not None:
            margin = c["home_score"] - c["away_score"]
        notes = c.get("call") or ""
        if c.get("status") == "provisional" or c.get("provisional"):
            notes = ("PROVISIONAL: " + notes).strip()
        games.append(GameProjection(
            source="armchair_logan",
            fetched_at=data.get("last_update") or ts,
            game_id=game_id(away, home),
            home=home, away=away,
            spread_proj=float(margin) if margin is not None else None,
            total_proj=float(c["total"]) if c.get("total") is not None else None,
            home_win_prob=None,
            notes=notes,
            raw={"away_score": c.get("away_score"), "home_score": c.get("home_score"),
                 "status": c.get("status"), "qbs": (c.get("lineup") or {})},
        ))
    note = f"last_update={data.get('last_update')} policy={((data.get('prediction_policy') or {}).get('description') or '')[:80]}"
    return SourceResult("armchair_logan", True, "api", ts, games=games, notes=note)
