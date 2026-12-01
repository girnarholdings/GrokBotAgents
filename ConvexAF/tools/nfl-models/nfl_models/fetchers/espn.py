from __future__ import annotations

from pathlib import Path

from nfl_models.http import get_json
from nfl_models.schema import GameProjection, MarketLine, SourceResult
from nfl_models.fetchers.util import american_int, game_id, now_iso, team

SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={ymd}"
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={eid}"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    ymd = date.replace("-", "")
    try:
        board = get_json(SCOREBOARD.format(ymd=ymd), cache_dir=cache_dir, cache_key=f"espn_sb_{ymd}")
    except Exception as e:
        return SourceResult("espn_fpi", False, "api", ts, error=str(e))
    games, markets, err = [], [], None
    for ev in board.get("events") or []:
        eid = ev.get("id")
        try:
            d = get_json(SUMMARY.format(eid=eid), cache_dir=cache_dir, cache_key=f"espn_{eid}")
        except Exception as e:
            err = (err + "; " if err else "") + f"{eid}: {e}"
            continue
        comps = ev.get("competitions") or [{}]
        c = comps[0]
        home = away = None
        for tm in c.get("competitors") or []:
            ab = team((tm.get("team") or {}).get("abbreviation") or "")
            if tm.get("homeAway") == "home":
                home = ab
            else:
                away = ab
        if not home or not away:
            continue
        gid = game_id(away, home)
        pred = d.get("predictor") or {}
        hwp = pred.get("homeTeam", {}).get("gameProjection")
        games.append(GameProjection(
            source="espn_fpi", fetched_at=ts, game_id=gid, home=home, away=away,
            home_win_prob=(float(hwp) / 100.0) if hwp is not None else None,
        ))
        for p in d.get("pickcenter") or []:
            if (p.get("provider") or {}).get("name") != "DraftKings":
                continue
            ho, ao = p.get("homeTeamOdds") or {}, p.get("awayTeamOdds") or {}
            markets.append(MarketLine(
                source="espn_dk", fetched_at=ts, game_id=gid, home=home, away=away,
                home_spread=p.get("spread"),  # typically the favorite's spread; ESPN uses home-centric? details like "CHI -1.5"
                total=p.get("overUnder"),
                over_price=american_int(p.get("overOdds")),
                under_price=american_int(p.get("underOdds")),
                home_ml=american_int(ho.get("moneyLine")),
                away_ml=american_int(ao.get("moneyLine")),
                home_spread_price=american_int(ho.get("spreadOdds")),
                away_spread_price=american_int(ao.get("spreadOdds")),
                notes=p.get("details") or "",
            ))
    return SourceResult("espn_fpi", bool(games), "api", ts, games=games, markets=markets,
                        error=err, notes=f"{len(games)} games")
