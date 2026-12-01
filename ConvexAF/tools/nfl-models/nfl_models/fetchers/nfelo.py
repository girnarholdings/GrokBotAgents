"""nfelo (nfeloapp.com) game projections.

The /games/ page renders one card per game ("View game details for AWAY at HOME")
linking to a game page that publishes: model spread (home), market win prob,
model win prob, spread pick, cover probability, and expected value.
Rewritten 2026-11-30 (the old ratings-JSON parse stopped matching).
"""
from __future__ import annotations

import html as _html
import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, now_iso, team

BASE = "https://www.nfeloapp.com"
URL = BASE + "/games/"


def _text(h: str) -> str:
    h = h[h.find("<body"):] if "<body" in h else h
    h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " | ", h)
    t = _html.unescape(re.sub(r"(\s*\|\s*)+", " | ", t))
    return t


def _num(pat: str, t: str):
    m = re.search(pat, t)
    if not m:
        return None
    try:
        return float(m.group(1).replace("+", "").replace(",", ""))
    except ValueError:
        return None


def parse_game_page(t: str) -> dict:
    out = {}
    out["model_spread_home"] = _num(r"Model Spread \| ([+-]?\d+(?:\.\d+)?)", t)
    out["market_wp_home"] = _num(r"Win Probability \| Market \| (\d+(?:\.\d+)?)%", t)
    out["model_wp_home"] = _num(r"Win Probability \| Market \| [\d.]+% \| Model \| (\d+(?:\.\d+)?)%", t)
    m = re.search(r"Spread Pick \| ([A-Za-z0-9 .]+?) \| ([+-]?\d+(?:\.\d+)?)", t)
    if m:
        out["pick_team"], out["pick_line"] = m.group(1).strip(), float(m.group(2))
    out["ev"] = _num(r"Expected Value \| ([+-]?\d+(?:\.\d+)?)%", t)
    out["cover_prob"] = _num(r"Cover Probability \| (\d+(?:\.\d+)?)%", t)
    out["open_home"] = _num(r"Opening \| ([+-]?\d+(?:\.\d+)?)", t)
    out["current_home"] = _num(r"Current \| ([+-]?\d+(?:\.\d+)?)", t)
    out["market_regression"] = _num(r"Market Regression \| ([+-]?\d+(?:\.\d+)?)", t)
    out["net_qb_adj"] = _num(r"Net QB Adjustment \| ([+-]?\d+(?:\.\d+)?)", t)
    return out


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    games, err = [], None
    try:
        ghtml = get(URL, cache_dir=cache_dir, cache_key="nfelo_games")
        cards = re.findall(r'View game details for ([A-Z]{2,3}) at ([A-Z]{2,3})" href="([^"]+)"', ghtml)
        seen = set()
        for away0, home0, href in cards:
            away, home = team(away0) or away0, team(home0) or home0
            gid = game_id(away, home)
            if gid in seen:
                continue
            seen.add(gid)
            slug = href.strip("/").split("/")[-1]
            try:
                page = get(BASE + href, cache_dir=cache_dir, cache_key=f"nfelo_game_{slug}"[:80])
            except Exception as e:  # keep going
                err = f"{gid}: {e}"
                continue
            info = parse_game_page(_text(page))
            ms = info.get("model_spread_home")
            if ms is None:
                continue
            wp = info.get("model_wp_home")
            note = (f"nfelo model {home} {ms:+.1f}; pick {info.get('pick_team')} {info.get('pick_line')}"
                    f" cover {info.get('cover_prob')}% EV {info.get('ev')}%; market WP {info.get('market_wp_home')}%"
                    f" model WP {wp}%; QB adj {info.get('net_qb_adj')}; mkt regression {info.get('market_regression')}")
            games.append(GameProjection(
                source="nfelo", fetched_at=ts, game_id=gid, home=home, away=away,
                spread_proj=-ms,  # page uses home line convention (negative = home favored)
                home_win_prob=(wp / 100.0) if wp is not None else None,
                notes=note, raw={**info, "url": BASE + href},
            ))
        if not cards:
            err = "no game cards on nfelo games page"
    except Exception as e:
        err = str(e)
    return SourceResult("nfelo", bool(games), "scrape", ts, games=games, error=None if games else err,
                        notes=f"{len(games)} games from nfelo game pages")
