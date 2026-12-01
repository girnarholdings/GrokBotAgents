#!/usr/bin/env python3
"""Rebuild ConvexAF/index.html from the dashboards/ folder (newest first).
Usage: python3 build_index.py <ConvexAF dir>"""
import html, pathlib, re, sys
from datetime import datetime

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1])
rows = []
for f in sorted((root / "dashboards").glob("*.html"), reverse=True):
    m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.html$", f.name)
    date, game = (m.group(1), m.group(2)) if m else ("", f.stem)
    t = re.search(r"<title>([^<]*)", f.read_text(errors="ignore"))
    title = t.group(1).strip() if t else game
    pdf = f.with_suffix(".pdf")
    day = datetime.strptime(date, "%Y-%m-%d").strftime("%a %b %-d, %Y") if date else ""
    pdf_link = f' · <a href="dashboards/{pdf.name}">PDF</a>' if pdf.exists() else ""
    rows.append(f'<a class="card" href="dashboards/{f.name}"><div class="k">{html.escape(day)} · {html.escape(game)}</div>'
                f'<h3>{html.escape(title)}</h3></a>' + (f'<div class="sub">{pdf_link[3:]}</div>' if pdf_link else ""))
top = rows[0].replace('class="card"', 'class="card top"', 1) if rows else '<p>No dashboards yet.</p>'
rest = "\n".join(rows[1:])
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ConvexAF · GrokBotAgents</title>
<style>
body{{margin:0;background:#f4f3f0;color:#1d2433;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}}
header{{background:#0f2d52;color:#fff;padding:36px 24px}}header .w,main{{max-width:880px;margin:0 auto}}
header h1{{margin:0;font-size:30px;letter-spacing:-.01em}}header p{{margin:6px 0 0;opacity:.8}}header a{{color:#cfe0f5}}
main{{padding:26px 20px}}h2{{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#5b6170;margin:26px 0 10px}}
a.card{{display:block;background:#fff;border:1px solid #e3e1db;border-radius:12px;padding:18px 22px;text-decoration:none;color:inherit;margin-top:12px}}
a.card:hover{{border-color:#0f2d52}}a.card.top{{border:2px solid #0f2d52}}a.card h3{{margin:2px 0 0;color:#0f2d52;font-size:19px}}
.k{{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#7a7f8a}}.top .k::before{{content:"LATEST · ";color:#0f2d52;font-weight:700}}
.sub{{font-size:13px;margin:6px 4px 0}}.sub a{{color:#0f2d52}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}.grid a.card{{margin:0}}
footer{{max-width:880px;margin:20px auto 40px;padding:0 20px;color:#8a8f99;font-size:13px}}
</style></head><body>
<header><div class="w"><p><a href="../">GrokBotAgents</a></p><h1>ConvexAF</h1>
<p>Multi-model consensus · X alpha · adversarial checks · live Kalshi / Polymarket pricing</p></div></header>
<main>
<h2>Dashboards</h2>
{top}
{rest}
<h2>Research</h2>
<div class="grid">
<a class="card" href="https://github.com/girnarholdings/GrokBotAgents/blob/main/ConvexAF/catalog/MODELS.md"><div class="k">Catalog</div><h3>Model &amp; props sources</h3></a>
<a class="card" href="https://github.com/girnarholdings/GrokBotAgents/blob/main/ConvexAF/catalog/INDEX.md"><div class="k">Catalog</div><h3>One-line index</h3></a>
<a class="card" href="https://github.com/girnarholdings/GrokBotAgents/tree/main/ConvexAF/runs"><div class="k">Runs</div><h3>Reports &amp; X alpha</h3></a>
<a class="card" href="https://github.com/girnarholdings/GrokBotAgents/tree/main/ConvexAF/skills"><div class="k">Skills</div><h3>nfl_combo process</h3></a>
</div>
</main>
<footer>Research only. Not betting advice. Prices on each dashboard are fetched live at render time.</footer>
</body></html>
"""
(root / "index.html").write_text(page)
print(f"index.html: {len(rows)} dashboard(s)")
