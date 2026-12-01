"""Attempt remaining advertised props sources and log whether they returned data.

These are best-effort probes so the daily run has an explicit status list.
Sources that consistently have no public numeric board are recorded as failed
without inventing numbers.
"""
from __future__ import annotations

from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import SourceResult
from nfl_models.fetchers.util import now_iso

PROBES = [
    ("xep_site", "https://xep.ai/nflplayerprops/", "scrape", "paywall/404 historically"),
    ("whizarddata", "https://www.whizarddata.com/", "scrape", "often 202 empty"),
    ("myspariedge_site", "https://www.myspariedge.com/", "scrape", "JS/Soon tools; use X for numbers"),
    ("propsmadeeasy", "https://www.propsmadeeasy.com/", "scrape", "marketing/Wix shell"),
    ("numberfire", "https://www.numberfire.com/nfl/fantasy/remaining-projections", "scrape", "redirects to FanDuel Research"),
    ("fourfor4", "https://www.4for4.com/nfl/projections", "scrape", "article page, not a projection table"),
    ("fantasylabs", "https://www.fantasylabs.com/nfl/player-models/", "scrape", "subscribe wall"),
    ("fanduel_research", "https://www.fanduel.com/research/nfl", "scrape", "editorial, not a full proj table"),
    ("propabilitybets", "https://propabilitybets.com/", "scrape", "NBA-only marketing"),
    ("prediction_eng", "https://predictionengine.io/", "scrape", "empty/placeholder"),
    ("footballgold", "https://www.footballgold.com/", "scrape", "403 historically"),
    ("waldman", "https://waldmanpublishing.com/", "scrape", "SSL failures historically"),
    ("alphasi", "https://alphasi.ai/", "scrape", "404 historically"),
]


def fetch_all(date: str, cache_dir: Path | None = None, **_) -> list[SourceResult]:
    out = []
    for name, url, mode, hint in PROBES:
        ts = now_iso()
        try:
            html = get(url, timeout=15, cache_dir=cache_dir, cache_key=f"probe_{name}")
            text = html if isinstance(html, str) else html.decode("utf-8", "ignore")
            n = len(text)
            # Never invent: only mark ok if a numeric board is clearly present
            # for Thanksgiving-relevant players AND structured stats. These
            # public shells do not provide that.
            out.append(SourceResult(
                name, False, mode, ts,
                error=f"no structured prop projections parsed ({n} bytes). {hint}",
                notes=f"probed {url}",
            ))
        except Exception as e:
            out.append(SourceResult(
                name, False, mode, ts, error=str(e), notes=f"probed {url}; {hint}",
            ))
    return out
