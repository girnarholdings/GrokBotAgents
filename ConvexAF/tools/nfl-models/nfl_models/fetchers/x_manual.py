"""Semi-structured X (Twitter) ingest. Reads manual/x_ingest.json if present.

Schema for each item:
  {
    "source": "MySpariEdge",
    "handle": "MySpariEdge",
    "posted_at": "2026-11-26T17:15:00Z",
    "url": "https://x.com/...",
    "text": "...",
    "games": [{"game_id": "CHI@DET", "spread_proj": 1.5, "total_proj": null, "home_win_prob": 0.66, "notes": "DET +1.5 66.1%"}],
    "props": [{"game_id": "PHI@DAL", "player": "Saquon Barkley", "team": "PHI", "market": "rush_yds", "projection": 76.4}]
  }
"""
from __future__ import annotations

import json
from pathlib import Path

from nfl_models.schema import GameProjection, PlayerProp, SourceResult
from nfl_models.fetchers.util import now_iso

DEFAULT_PATHS = [
    Path("/workspace/nfl-models/manual/x_ingest.json"),
    Path("manual/x_ingest.json"),
]


def fetch(date: str, cache_dir: Path | None = None, ingest_path: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    path = ingest_path
    if path is None:
        for p in DEFAULT_PATHS:
            if p.exists():
                path = p
                break
    if path is None or not Path(path).exists():
        return SourceResult(
            "x_manual", False, "manual", ts,
            error="no manual/x_ingest.json — add X posts there after a public read",
        )
    items = json.loads(Path(path).read_text())
    games, props = [], []
    sources = []
    for it in items:
        src = f"x:{it.get('source') or it.get('handle') or 'unknown'}"
        sources.append(src)
        fetched = it.get("posted_at") or ts
        for g in it.get("games") or []:
            away, home = (g.get("game_id") or "??@??").split("@", 1)
            games.append(GameProjection(
                source=src, fetched_at=fetched, game_id=g["game_id"],
                home=home, away=away,
                spread_proj=g.get("spread_proj"),
                total_proj=g.get("total_proj"),
                home_win_prob=g.get("home_win_prob"),
                notes=g.get("notes") or (it.get("text") or "")[:180],
            ))
        for p in it.get("props") or []:
            props.append(PlayerProp(
                source=src, fetched_at=fetched,
                game_id=p.get("game_id") or "",
                player=p.get("player") or "",
                team=p.get("team") or "",
                market=p.get("market") or "",
                projection=p.get("projection"),
                prob=p.get("prob"),
                line=p.get("line"),
                notes=p.get("notes") or "",
            ))
    return SourceResult("x_manual", True, "manual", ts, games=games, props=props,
                        notes=f"{len(items)} posts, sources={sorted(set(sources))}")
