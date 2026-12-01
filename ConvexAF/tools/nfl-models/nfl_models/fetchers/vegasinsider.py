from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import MarketLine, SourceResult
from nfl_models.fetchers.util import american_int, game_id, html_to_text, now_iso, team

URL = "https://www.vegasinsider.com/nfl/odds/las-vegas/"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    """Opener + current consensus / DK columns from the VI grid (best-effort)."""
    ts = now_iso()
    try:
        t = html_to_text(get(URL, cache_dir=cache_dir, cache_key="vegasinsider"))
    except Exception as e:
        return SourceResult("vegasinsider", False, "scrape", ts, error=str(e))
    markets = []
    # Row pairs: |107|Bears|+2.5|-110|-1.5|-108|... then Lions row. Open is first spread column.
    # This grid is brittle; we only extract opener + first numbered team pairs nearby 'Open'.
    pair = re.compile(
        r"\|(\d+)\|([A-Za-z .]+)\|([+−–-]\d+(?:\.\d+)?)\|([+−–-]\d+)\|"  # open spread/price away or first
        r"([+−–-]\d+(?:\.\d+)?)\|([+−–-]\d+)"  # next book (often bet365)
    )
    # Too messy to fully parse every book; grab Open column for known nicknames in sequence.
    nick = re.findall(r"\|(\d{3})\|([A-Za-z .]+)\|([+−–-]\d+(?:\.\d+)?)\|([+−–-]\d+)", t)
    # Group consecutive ids (away, home) that differ by 1
    i = 0
    def num(s):
        return float(str(s).replace("−", "-").replace("–", "-"))
    rows = [(int(a), team(b) or b, num(c), american_int(d)) for a, b, c, d in nick]
    used = set()
    for i, row in enumerate(rows[:-1]):
        a, b = rows[i], rows[i + 1]
        if a[0] + 1 == b[0] and (a[0], b[0]) not in used:
            used.add((a[0], b[0]))
            away, home = a[1], b[1]
            if not isinstance(away, str) or len(away) > 3 or not isinstance(home, str) or len(home) > 3:
                # team() should have mapped nicknames
                pass
            if not (isinstance(away, str) and len(away) <= 3 and isinstance(home, str) and len(home) <= 3):
                continue
            markets.append(MarketLine(
                source="vegasinsider", fetched_at=ts, game_id=game_id(away, home),
                home=home, away=away,
                opener_home_spread=b[2],  # home's open number
                notes=f"VI open away {away} {a[2]} / home {home} {b[2]}",
            ))
    return SourceResult("vegasinsider", bool(markets), "scrape", ts, markets=markets,
                        error=None if markets else "no openers parsed",
                        notes=f"{len(markets)} openers")
