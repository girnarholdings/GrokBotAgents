from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


def to_dict(obj: Any) -> Any:
    if hasattr(obj, "to_dict"):
        return obj.to_dict()
    if isinstance(obj, list):
        return [to_dict(x) for x in obj]
    if isinstance(obj, dict):
        return {k: to_dict(v) for k, v in obj.items()}
    return obj


@dataclass
class GameProjection:
    source: str
    fetched_at: str
    game_id: str  # AWAY@HOME, e.g. CHI@DET
    home: str
    away: str
    spread_proj: Optional[float] = None  # home margin; + = home favored
    total_proj: Optional[float] = None
    home_win_prob: Optional[float] = None  # 0-1
    notes: str = ""
    raw: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


@dataclass
class PlayerProp:
    source: str
    fetched_at: str
    game_id: str
    player: str
    team: str
    market: str  # pass_yds, rush_yds, rec_yds, receptions, atd, first_td
    projection: Optional[float] = None
    prob: Optional[float] = None  # 0-1 when the source publishes a probability
    line: Optional[float] = None
    lower: Optional[float] = None
    upper: Optional[float] = None
    over_odds: Optional[int] = None
    under_odds: Optional[int] = None
    hit_over: Optional[int] = None
    hit_n: Optional[int] = None
    notes: str = ""
    raw: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class MarketLine:
    source: str
    fetched_at: str
    game_id: str
    home: str
    away: str
    home_spread: Optional[float] = None
    home_spread_price: Optional[int] = None
    away_spread_price: Optional[int] = None
    total: Optional[float] = None
    over_price: Optional[int] = None
    under_price: Optional[int] = None
    home_ml: Optional[int] = None
    away_ml: Optional[int] = None
    spread_handle_home_pct: Optional[float] = None
    spread_tickets_home_pct: Optional[float] = None
    ml_handle_home_pct: Optional[float] = None
    ml_tickets_home_pct: Optional[float] = None
    total_handle_over_pct: Optional[float] = None
    total_tickets_over_pct: Optional[float] = None
    opener_home_spread: Optional[float] = None
    opener_total: Optional[float] = None
    line_move_notes: str = ""
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SourceResult:
    source: str
    ok: bool
    mode: str  # "scrape" | "api" | "manual"
    fetched_at: str
    games: list = field(default_factory=list)
    props: list = field(default_factory=list)
    markets: list = field(default_factory=list)
    error: Optional[str] = None
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "ok": self.ok,
            "mode": self.mode,
            "fetched_at": self.fetched_at,
            "error": self.error,
            "notes": self.notes,
            "games": [to_dict(g) for g in self.games],
            "props": [to_dict(p) for p in self.props],
            "markets": [to_dict(m) for m in self.markets],
        }
