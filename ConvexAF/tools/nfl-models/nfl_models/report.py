from __future__ import annotations

from datetime import datetime, timezone, timedelta


ET = timezone(timedelta(hours=-5), name="ET")


def _pct(x):
    return f"{x*100:.1f}%" if isinstance(x, (int, float)) else "—"


def _odds(x):
    if x is None:
        return "—"
    return f"{int(x):+d}"


def render_markdown(date: str, source_results, consensus, props, game_legs, prop_legs, parlays, notes: dict) -> str:
    now = datetime.now(ET).strftime("%I:%M %p ET")
    lines = [
        f"# NFL model report — {date}",
        f"Generated {now}. Model-backed only. No bets placed. Do not post to X.",
        "",
        "## Sources",
    ]
    for r in source_results:
        status = "OK" if r.ok else "FAILED"
        lines.append(f"- **{r.source}** ({r.mode}): {status} — {r.notes or ''} {('ERROR: ' + r.error) if r.error else ''}")
    lines += ["", "## Game consensus"]
    for g in consensus:
        m = g.get("market") or {}
        lines.append(f"### {g['away']} @ {g['home']}")
        lines.append(
            f"DK: home spread {m.get('home_spread')} ({_odds(m.get('home_spread_price'))} / {_odds(m.get('away_spread_price'))}), "
            f"total {m.get('total')} (o{_odds(m.get('over_price'))} / u{_odds(m.get('under_price'))}), "
            f"ML {g['away']} {_odds(m.get('away_ml'))} / {g['home']} {_odds(m.get('home_ml'))}"
        )
        if m.get("spread_handle_home_pct") is not None:
            lines.append(
                f"Splits: spread home handle {m.get('spread_handle_home_pct')}% / tickets {m.get('spread_tickets_home_pct')}%; "
                f"over handle {m.get('total_handle_over_pct')}% / tickets {m.get('total_tickets_over_pct')}%."
            )
        if g.get("sharp_flags"):
            lines.append("Sharp flags: " + "; ".join(g["sharp_flags"]))
        lines.append(
            f"Spread: home covers {g['home_cover_count']}–{g['away_cover_count']} models, "
            f"avg P { _pct(g.get('avg_p_home_cover')) } vs implied { _pct(g.get('implied_home_cover')) } "
            f"(edge {_pct(g.get('edge_home'))})."
        )
        lines.append(
            f"Total: over {g['over_count']}–{g['under_count']} under, "
            f"avg P(over) { _pct(g.get('avg_p_over')) } vs implied { _pct(g.get('implied_over')) } "
            f"(under edge {_pct(g.get('edge_under'))})."
        )
        lines.append("")
        lines.append("| Source | Home margin | Total | Home win % |")
        lines.append("|---|---:|---:|---:|")
        for row in g["models"]:
            lines.append(
                f"| {row['source']} | {row['spread_proj'] if row['spread_proj'] is not None else '—'} "
                f"| {row['total_proj'] if row['total_proj'] is not None else '—'} "
                f"| {_pct(row['home_win_prob'])} |"
            )
        lines.append("")
    lines += ["", "## Ranked game legs", ""]
    for i, leg in enumerate(game_legs[:15], 1):
        lines.append(
            f"{i}. **{leg['label']}** ({_odds(leg['price'])}) — {leg['model_count']} of {leg['n_models']} "
            f"models, P {_pct(leg['model_prob'])} vs implied {_pct(leg['implied'])}, edge {_pct(leg['edge'])}"
        )
    lines += ["", "## Ranked prop legs (model vs DK)", ""]
    for i, leg in enumerate(prop_legs[:25], 1):
        lines.append(
            f"{i}. **{leg['label']}** ({_odds(leg['price'])}) — {leg['model_count']} models, "
            f"P {_pct(leg['model_prob'])} vs implied {_pct(leg['implied'])}, edge {_pct(leg['edge'])}"
            + (f", hit {leg['hit_rate']}" if leg.get("hit_rate") else "")
        )
    lines += ["", "## Candidate 2–3 leg parlays (auto, pre-SGP)", ""]
    lines.append("Same-game parlays will be repriced shorter by the book. Payouts below multiply the listed prices.")
    for i, p in enumerate(parlays, 1):
        lab = " + ".join(l["label"] for l in p["legs"])
        lines.append(
            f"{i}. {lab} → {p['american']} (break-even {p['break_even']}%, rough hit {p['rough_hit']*100:.1f}%)"
            + (" [SGP]" if p["same_game"] else " [cross-game]")
        )
    if notes.get("caveats"):
        lines += ["", "## Caveats", ""]
        for c in notes["caveats"]:
            lines.append(f"- {c}")
    if notes.get("manual"):
        lines += ["", "## Manual / timing notes", "", notes["manual"]]
    return "\n".join(lines) + "\n"
