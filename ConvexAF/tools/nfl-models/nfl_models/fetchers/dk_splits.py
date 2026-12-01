from __future__ import annotations

import re
from pathlib import Path

from nfl_models.http import get
from nfl_models.schema import MarketLine, SourceResult
from nfl_models.fetchers.util import american_int, game_id, html_to_text, now_iso, team

URL = "https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=88808&tb_edate=n7days"


def fetch(date: str, cache_dir: Path | None = None, **_) -> SourceResult:
    ts = now_iso()
    try:
        t = html_to_text(get(URL, cache_dir=cache_dir, cache_key="dk_splits"))
    except Exception as e:
        return SourceResult("dk_splits", False, "scrape", ts, error=str(e))
    markets = []
    # CHI Bears @|DET Lions|Thu 11/26 · 1:00 PM ET|...|Moneyline|DET Lions|−101|43%|56%|CHI Bears|−116|57%|44%|Spread|CHI Bears -1.5|−103|49%|47%|DET Lions +1.5|−117|51%|53%|Total|Over 56.5|−106|72%|62%|Under 56.5|−113|28%|38%|Line movement|...
    block = re.compile(
        r"\|([A-Z]{2,3}) [^|]+ @\|([A-Z]{2,3}) [^|]+\|[^|]+\|"
        r"Selection\|Odds\|Handle\|Bets\|Moneyline\|"
        r"([^|]+)\|([+−–-]\d+)\|(\d+)%\|(\d+)%\|"
        r"([^|]+)\|([+−–-]\d+)\|(\d+)%\|(\d+)%\|Spread\|"
        r"([^|]+)\|([+−–-]\d+)\|(\d+)%\|(\d+)%\|"
        r"([^|]+)\|([+−–-]\d+)\|(\d+)%\|(\d+)%\|Total\|"
        r"Over ([0-9.]+)\|([+−–-]\d+)\|(\d+)%\|(\d+)%\|"
        r"Under [0-9.]+\|([+−–-]\d+)\|(\d+)%\|(\d+)%"
        r"(?:\|Line movement\|([^|]+))?",
        re.S,
    )
    for m in block.finditer(t):
        away, home = team(m.group(1)), team(m.group(2))
        # Identify which spread row is the home team
        s1, s2 = m.group(11), m.group(15)
        def parse_spread_label(lab):
            # "DET Lions +1.5" or "CHI Bears -1.5"
            mm = re.search(r"([A-Z]{2,3}) .*?([+−–-]\d+(?:\.\d+)?)", lab)
            if not mm:
                return None, None
            return team(mm.group(1)), float(str(mm.group(2)).replace("−", "-").replace("–", "-"))
        t1, v1 = parse_spread_label(s1)
        t2, v2 = parse_spread_label(s2)
        home_spread = v1 if t1 == home else v2 if t2 == home else None
        home_sp_price = american_int(m.group(12) if t1 == home else m.group(16))
        away_sp_price = american_int(m.group(16) if t1 == home else m.group(12))
        sh = float(m.group(13) if t1 == home else m.group(17))
        st = float(m.group(14) if t1 == home else m.group(18))
        # MLs
        ml1, ml2 = m.group(3), m.group(7)
        def is_home(lab):
            return team(lab.split()[0]) == home or home in (team(x) for x in lab.split())
        if is_home(ml1):
            home_ml, away_ml = american_int(m.group(4)), american_int(m.group(8))
            mh, mt = float(m.group(5)), float(m.group(6))
        else:
            home_ml, away_ml = american_int(m.group(8)), american_int(m.group(4))
            mh, mt = float(m.group(9)), float(m.group(10))
        markets.append(MarketLine(
            source="dk_splits", fetched_at=ts, game_id=game_id(away, home),
            home=home, away=away,
            home_spread=home_spread,
            home_spread_price=home_sp_price,
            away_spread_price=away_sp_price,
            total=float(m.group(19)),
            over_price=american_int(m.group(20)),
            under_price=american_int(m.group(23)),
            home_ml=home_ml, away_ml=away_ml,
            spread_handle_home_pct=sh, spread_tickets_home_pct=st,
            ml_handle_home_pct=mh, ml_tickets_home_pct=mt,
            total_handle_over_pct=float(m.group(21)),
            total_tickets_over_pct=float(m.group(22)),
            line_move_notes=(m.group(26) or "").strip(),
        ))
    return SourceResult("dk_splits", bool(markets), "scrape", ts, markets=markets,
                        error=None if markets else "no splits parsed",
                        notes=f"{len(markets)} games")
