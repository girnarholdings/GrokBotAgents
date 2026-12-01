from __future__ import annotations

import json
import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import PlayerProp, SourceResult
from nfl_models.fetchers.util import now_iso, team as team_ab

URLS = {
    "QB": "https://www.fantasypros.com/nfl/projections/qb.php?week={week}",
    "RB": "https://www.fantasypros.com/nfl/projections/rb.php?week={week}",
    "WR": "https://www.fantasypros.com/nfl/projections/wr.php?week={week}",
    "TE": "https://www.fantasypros.com/nfl/projections/te.php?week={week}",
    "K": "https://www.fantasypros.com/nfl/projections/k.php?week={week}",
}

FIELD_MAP = {
    "pass_yds": "pass_yds",
    "pass_att": "pass_att",
    "pass_cmp": "pass_cmp",
    "pass_tds": "pass_td",
    "pass_ints": "pass_int",
    "rush_yds": "rush_yds",
    "rush_att": "rush_att",
    "rush_tds": "rush_td",
    "rec_yds": "rec_yds",
    "rec": "receptions",
    "recs": "receptions",
    "rec_tds": "rec_td",
    "fg": "fg",
    "xpt": "xp",
    "xp": "xp",
}


def _week_for(date: str) -> int:
    from datetime import date as d
    y, m, dd = map(int, date.split("-"))
    start = d(y, 9, 10)
    week = 1 + max(0, (d(y, m, dd) - start).days) // 7
    return min(max(week, 1), 18)


def _rows_from_html(html: str) -> list[dict]:
    # Public pages embed a "rows":[{...}] JSON blob (top 10 per position).
    m = re.search(r'"rows"\s*:\s*(\[\{.*?\}\])\s*[,}]', html, re.S)
    if not m:
        # looser
        m = re.search(r'"rows":(\[\{.+?\}\])', html, re.S)
    if not m:
        return []
    blob = m.group(1)
    # truncate to first complete array
    try:
        rows, _ = json.JSONDecoder().raw_decode(blob)
        return rows if isinstance(rows, list) else []
    except Exception:
        return []


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    week = _week_for(date)
    props, n_players, err = [], 0, None
    for pos, url in URLS.items():
        try:
            html = get(url.format(week=week), timeout=40, cache_dir=cache_dir, cache_key=f"fp_{pos}_{week}")
        except Exception as e:
            err = (err + "; " if err else "") + f"{pos}: {e}"
            continue
        rows = _rows_from_html(html)
        n_players += len(rows)
        for r in rows:
            pl = r.get("player") or {}
            name = (pl.get("name") or r.get("name") or "").strip()
            tm = team_ab(pl.get("team") or r.get("team") or "") or (pl.get("team") or "")
            if not name:
                continue
            mapped = {}
            for src, mkt in FIELD_MAP.items():
                if r.get(src) is not None:
                    try:
                        mapped[mkt] = float(r[src])
                    except (TypeError, ValueError):
                        pass
            if "fg" in mapped or "xp" in mapped:
                mapped["kick_pts"] = 3.0 * mapped.get("fg", 0.0) + mapped.get("xp", 0.0)
            for mkt, val in mapped.items():
                if mkt in ("rush_td", "rec_td", "fg", "xp"):
                    continue
                props.append(PlayerProp(
                    source="fantasypros", fetched_at=ts, game_id="",
                    player=name, team=tm, market=mkt, projection=val,
                    notes=f"FantasyPros consensus week {week} (public top-10 {pos})",
                ))
            xtd = mapped.get("rush_td", 0.0) + mapped.get("rec_td", 0.0) if False else (
                (r.get("rush_tds") or 0) + (r.get("rec_tds") or 0)
            )
            try:
                xtd = float(xtd or 0)
            except (TypeError, ValueError):
                xtd = 0
            if xtd:
                import math
                props.append(PlayerProp(
                    source="fantasypros", fetched_at=ts, game_id="",
                    player=name, team=tm, market="atd",
                    projection=xtd, prob=1 - math.exp(-xtd),
                    notes="P(ATD)=1-exp(-xTD) from FP rush+rec TDs",
                ))
    notes = f"{len(props)} prop rows from {n_players} public-page players (top-10/position); week={week}"
    return SourceResult(
        "fantasypros", bool(props), "scrape", ts, props=props,
        error=err, notes=notes,
    )
