from __future__ import annotations

import math
import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import GameProjection, SourceResult
from nfl_models.fetchers.util import game_id, html_to_text, now_iso, team

URL = "https://www.dimers.com/bet-hub/nfl/schedule"
SD = 13.0  # used only if we need a margin from win%


def _invnorm(p: float) -> float:
    # Acklam approximation
    if p <= 0: return -6
    if p >= 1: return 6
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577509590705e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5]) * q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        t = html_to_text(get(URL, cache_dir=cache_dir, cache_key="dimers"))
    except Exception as e:
        return SourceResult("dimers", False, "scrape", ts, error=str(e))
    games = []
    # Nov 26, 1:00 PM ET|Bears|52.9%|-1.0|Lions|47.1%|+1.0
    pat = re.compile(
        r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d+, [^|]+\|"
        r"([^|]+)\|([0-9.]+)%\|([+−–-]?\d+(?:\.\d+)?)\|([^|]+)\|([0-9.]+)%\|([+−–-]?\d+(?:\.\d+)?)"
    )
    def num(s):
        return float(str(s).replace("−", "-").replace("–", "-").replace("+", ""))
    for m in pat.finditer(t):
        away, home = team(m.group(2)), team(m.group(5))
        if not away or not home:
            continue
        hwp = float(m.group(6)) / 100.0
        # Dimers line next to home team is the home spread (e.g. Lions +1.0)
        home_line = num(m.group(7))
        # home margin ≈ -home_line (if listed as +1.0, Dimers has home as a 1-point dog)
        spread = -home_line
        games.append(GameProjection(
            source="dimers", fetched_at=ts, game_id=game_id(away, home),
            home=home, away=away, spread_proj=spread, home_win_prob=hwp,
            notes=f"dimers_home_line={m.group(7)}",
        ))
    return SourceResult("dimers", bool(games), "scrape", ts, games=games,
                        error=None if games else "no games parsed", notes=f"{len(games)} games")
