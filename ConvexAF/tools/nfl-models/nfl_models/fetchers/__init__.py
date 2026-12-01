from __future__ import annotations

from typing import Callable

from nfl_models.fetchers import (
    armchair_logan,
    closingline,
    dimers,
    dk_splits,
    dratings,
    espn,
    espn_proj,
    fantasypros,
    nfelo,
    oddsshark,
    props_catalog,
    propsims,
    rotowire_dk,
    sams_models,
    sasser,
    vegasinsider,
    x_manual,
)

# (name, mode, callable)
FETCHERS: list[tuple[str, str, Callable]] = [
    ("armchair_logan", "api", armchair_logan.fetch),
    ("sasser", "scrape", sasser.fetch),
    ("closingline", "scrape", closingline.fetch),
    ("dratings", "scrape", dratings.fetch),
    ("espn_fpi", "api", espn.fetch),
    ("dimers", "scrape", dimers.fetch),
    ("oddsshark", "scrape", oddsshark.fetch),
    ("nfelo", "scrape", nfelo.fetch),
    ("sams_models", "scrape", sams_models.fetch),
    ("rotowire_dk", "scrape", rotowire_dk.fetch),
    ("dk_splits", "scrape", dk_splits.fetch),
    ("vegasinsider", "scrape", vegasinsider.fetch),
    ("espn_proj", "api", espn_proj.fetch),
    ("fantasypros", "scrape", fantasypros.fetch),
    ("propsims", "api", propsims.fetch),
    ("x_manual", "manual", x_manual.fetch),
    ("props_catalog", "scrape", lambda date, **kw: _catalog(date, **kw)),
]

def _catalog(date, **kw):
    # FETCHERS expects a single SourceResult; wrap catalog probes into one rollup
    # plus individual results attached via a custom path in cli. Here we return
    # a rollup and stash extras on the result for cli to flatten.
    rows = props_catalog.fetch_all(date, **kw)
    from nfl_models.schema import SourceResult
    from nfl_models.fetchers.util import now_iso
    ok_n = sum(1 for r in rows if r.ok)
    r = SourceResult(
        "props_catalog", False, "scrape", now_iso(),
        error=None,
        notes="; ".join(f"{x.source}:{'ok' if x.ok else 'no-data'}({(x.error or '')[:80]})" for x in rows),
    )
    r.extra_results = rows  # type: ignore
    return r

