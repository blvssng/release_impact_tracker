"""Static dashboard: one self-contained HTML file (inline SVG, no chart library), ready for GitHub Pages."""
import html
import math
from datetime import datetime, timezone

E = html.escape
WHITE, GREY, DIM, LINE = "#f0f0f0", "#9a9a9a", "#5a5a5a", "#2a2a2a"
TYPE_STYLE = {"album": (WHITE, "none", 1.8), "ep": ("#b5b5b5", "none", 1.4), "single": ("#777777", "4 3", 1.2)}


def _split_label(s):
    return (s.split(" (")[0], "(" + s.split(" (", 1)[1]) if " (" in s else (s, "")


def bar_panel(rows, title, note):
    if not rows:
        return f'<section class="card"><h3>{E(title)}</h3><p class="dim">Not enough data.</p></section>'
    lo = min(0.9, min(r["p25_uplift"] for r in rows)) - 0.05
    hi = max(r["p75_uplift"] for r in rows) * 1.08
    W, LM, RM, rh = 520, 200, 70, 46
    x = lambda v: LM + (v - lo) / (hi - lo) * (W - LM - RM)
    h = rh * len(rows) + 34
    out = [f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{E(title)}">',
           f'<line x1="{x(1):.1f}" y1="8" x2="{x(1):.1f}" y2="{h - 22}" stroke="{GREY}" stroke-dasharray="3 3"/>',
           f'<text x="{x(1):.1f}" y="{h - 6}" text-anchor="middle" font-size="10" fill="{GREY}">baseline 1.0×</text>']
    for i, r in enumerate(rows):
        y, low = 10 + i * rh, r["low_sample"]
        main, sub = _split_label(str(r["segment"]))
        fill = DIM if low else WHITE
        x0, x1 = sorted((x(1), x(r["median_uplift"])))
        out.append(f'<text x="2" y="{y + 15}" font-size="12.5" fill="{WHITE}">{E(main)}</text>')
        if sub:
            out.append(f'<text x="2" y="{y + 29}" font-size="10" fill="{GREY}">{E(sub)}</text>')
        out.append(f'<rect x="{x0:.1f}" y="{y + 4}" width="{max(x1 - x0, 1):.1f}" height="15" rx="3" fill="{fill}"'
                   f'{" stroke=%s stroke-dasharray=%s" % (chr(34) + GREY + chr(34), chr(34) + "3 2" + chr(34)) if low else ""}>'
                   f'<title>{E(main)}: median {r["median_uplift"]}× (IQR {r["p25_uplift"]}–{r["p75_uplift"]}), n={r["n_releases"]}</title></rect>')
        a, b = x(r["p25_uplift"]), x(r["p75_uplift"])
        out.append(f'<path d="M{a:.1f} {y + 28}H{b:.1f}M{a:.1f} {y + 25}V{y + 31}M{b:.1f} {y + 25}V{y + 31}" stroke="{GREY}" stroke-width="1.3" fill="none"/>')
        out.append(f'<text x="{W - RM + 8}" y="{y + 16}" font-size="12" fill="{WHITE}" font-weight="600">{r["median_uplift"]:.2f}×</text>')
        out.append(f'<text x="{W - RM + 8}" y="{y + 30}" font-size="10" fill="{GREY}">n={r["n_releases"]}{" · low n" if low else ""}</text>')
    out.append("</svg>")
    return f'<section class="card"><h3>{E(title)}</h3>{"".join(out)}<p class="dim">{E(note)}</p></section>'


def timeline_svg(series, markers):
    W, H, L, R, T, B = 960, 250, 46, 12, 14, 26
    if len(series) < 2:
        return '<p class="dim">No attention data for this artist.</p>'
    days = [s[0] for s in series]
    vals = [s[1] for s in series]
    ma = [sum(vals[max(0, i - 6):i + 1]) / len(vals[max(0, i - 6):i + 1]) for i in range(len(vals))]
    top = max(vals) * 1.08
    x = lambda d: L + (d - days[0]).days / max((days[-1] - days[0]).days, 1) * (W - L - R)
    y = lambda v: H - B - v / top * (H - T - B)
    raw = " ".join(f"{x(d):.1f},{y(v):.1f}" for d, v in zip(days, vals))
    smooth = " ".join(f"{x(d):.1f},{y(v):.1f}" for d, v in zip(days, ma))
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Daily pageviews with release markers">']
    for frac in (0, .5, 1):
        v = top * frac / 1.08
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{LINE}"/><text x="{L - 6}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="10" fill="{GREY}">{int(v):,}</text>')
    out.append(f'<polyline points="{raw}" fill="none" stroke="{DIM}" stroke-width="1"/><polyline points="{smooth}" fill="none" stroke="{WHITE}" stroke-width="2"/>')
    for m in markers:
        if not (days[0] <= m["release_date"] <= days[-1]):
            continue
        col, dash, w = TYPE_STYLE.get(m["record_type"], (GREY, "none", 1))
        up = f'{m["uplift_ratio"]}× first-week uplift' if m["analysable"] and m["uplift_ratio"] else "uplift not measured (see data quality)"
        out.append(f'<g><line x1="{x(m["release_date"]):.1f}" x2="{x(m["release_date"]):.1f}" y1="{T}" y2="{H - B}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
                   f'<circle cx="{x(m["release_date"]):.1f}" cy="{T}" r="4" fill="{col}"/><title>{E(m["title"])} · {m["record_type"]} · {m["release_date"]} · {E(m["label_group"])} · {up}</title></g>')
    for i in range(0, len(days), max(len(days) // 6, 1)):
        out.append(f'<text x="{x(days[i]):.1f}" y="{H - 8}" font-size="10" fill="{GREY}" text-anchor="{'end' if x(days[i]) > W - 50 else 'middle'}">{days[i]:%b %Y}</text>')
    return "".join(out) + "</svg>"


def scatter_svg(rows):
    W, H, L, R, T, B = 640, 340, 56, 16, 14, 40
    if not rows:
        return ""
    lx = [math.log10(r["nb_fan"]) for r in rows]; ly = [math.log10(max(r["avg_daily_views_90d"], 1)) for r in rows]
    x0, x1, y0, y1 = math.floor(min(lx)), math.ceil(max(lx)), math.floor(min(ly)), math.ceil(max(ly))
    X = lambda v: L + (math.log10(v) - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: H - B - (math.log10(max(v, 1)) - y0) / (y1 - y0) * (H - T - B)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Deezer fans against average daily pageviews, log scales">']
    for e in range(x0, x1 + 1):
        out.append(f'<line x1="{X(10 ** e):.1f}" x2="{X(10 ** e):.1f}" y1="{T}" y2="{H - B}" stroke="{LINE}"/><text x="{X(10 ** e):.1f}" y="{H - B + 15}" font-size="10" fill="{GREY}" text-anchor="{'end' if X(10 ** e) > W - 40 else 'middle'}">{10 ** e:,}</text>')
    for e in range(y0, y1 + 1):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(10 ** e):.1f}" y2="{Y(10 ** e):.1f}" stroke="{LINE}"/><text x="{L - 6}" y="{Y(10 ** e) + 3:.1f}" font-size="10" fill="{GREY}" text-anchor="end">{10 ** e:,}</text>')
    out.append(f'<text x="{(L + W) / 2}" y="{H - 6}" font-size="11" fill="{GREY}" text-anchor="middle">Deezer fans (log scale)</text>'
               f'<text x="12" y="{(T + H) / 2}" font-size="11" fill="{GREY}" text-anchor="middle" transform="rotate(-90 12 {(T + H) / 2})">Avg daily pageviews, last 90 days (log)</text>')
    style = {"Growth opportunity": (WHITE, WHITE), "Established": (GREY, GREY), "Early stage": (DIM, DIM), "Re-engage fans": ("none", GREY)}
    n_lab = 0
    for r in rows:
        f, s = style[r["segment"]]
        cx, cy = X(r["nb_fan"]), Y(r["avg_daily_views_90d"])
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{6 if r["segment"] == "Growth opportunity" else 4.5}" fill="{f}" stroke="{s}" stroke-width="1.5"><title>{E(r["artist_name"])}: {r["nb_fan"]:,} fans, {int(r["avg_daily_views_90d"]):,} views/day, {r["segment"]}</title></circle>')
        if r["segment"] == "Growth opportunity":
            out.append(f'<text x="{cx + 9:.1f}" y="{cy + (-8 if n_lab % 2 else 14):.1f}" font-size="10.5" fill="{WHITE}">{E(r["artist_name"])}</text>')
            n_lab += 1
    return "".join(out) + "</svg>"


def spark(vals, w=90, h=22):
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    pts = " ".join(f"{i * w / (len(vals) - 1):.1f},{h - 2 - (v - lo) / max(hi - lo, 1) * (h - 4):.1f}" for i, v in enumerate(vals))
    return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true"><polyline points="{pts}" fill="none" stroke="{WHITE}" stroke-width="1.6"/></svg>'


CSS = """
*{box-sizing:border-box;margin:0;padding:0}body{background:#080808;color:#f0f0f0;font:300 15px/1.6 'DM Sans',system-ui,sans-serif;padding:0 0 70px}
h1,h2,h3{font-family:'Syne',system-ui,sans-serif;font-weight:800;letter-spacing:-.02em;line-height:1.1}.wrap{max-width:1100px;margin:0 auto;padding:0 24px}
header{padding:56px 0 24px}h1{font-size:clamp(32px,5vw,54px)}.sub{color:#9a9a9a;max-width:62ch;margin-top:12px}
.banner{display:inline-block;margin-top:18px;padding:7px 14px;border:1px dashed #9a9a9a;border-radius:8px;font-size:12px;letter-spacing:.1em;text-transform:uppercase}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:26px 0 8px}.kpi,.card{background:#141414;border:1px solid #232323;border-radius:18px;padding:20px}
.kpi b{display:block;font:800 30px/1.1 'Syne',sans-serif}.kpi span{font-size:12px;color:#9a9a9a}
h2{font-size:clamp(22px,2.6vw,30px);margin:54px 0 6px}.lead{color:#9a9a9a;max-width:66ch;margin-bottom:18px}.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px}
.card h3{font-size:17px;margin-bottom:10px}svg{width:100%;height:auto;display:block}.dim{color:#9a9a9a;font-size:12.5px;margin-top:8px}
select{background:#141414;color:#f0f0f0;border:1px solid #333;border-radius:8px;padding:9px 12px;font:inherit;margin-bottom:12px}.legend{font-size:12px;color:#9a9a9a;margin-top:8px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #232323}th{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9a9a9a;font-weight:500}td.n,th.n{text-align:right}
.tw{overflow-x:auto}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:800px){.two{grid-template-columns:1fr}}
.ok{color:#f0f0f0}.warn{color:#b5b5b5;font-style:italic}.bad{font-weight:700}ul{padding-left:18px}li{margin:6px 0;color:#c9c9c9}
"""
LIMITS = [
    "<b>Attention is not streams.</b> Wikipedia pageviews measure public curiosity about an artist, not plays or revenue. Internal streaming data would be the next step.",
    "<b>Uplift is an association, not proof a campaign caused it.</b> News, tours, viral moments and other releases also move attention. Releases within 7 days of another one are excluded for that reason.",
    "<b>Deezer fan counts are a snapshot,</b> not a history, so fan growth cannot be measured from one run. Scheduled refreshes build that history.",
    "<b>Small samples.</b> Groups with fewer than 5 releases are shown dashed and marked low n. Treat them as leads for investigation, not conclusions.",
    "<b>The artist list is a convenience sample,</b> not a full label roster, and label groups are matched from label names on Deezer.",
]


def build_html(data):
    """Render the whole dashboard from dashboard_data.load_dashboard_data(); returns one HTML string."""
    mode_label, summ = data["mode_label"], data["summary"]
    typ, lab, cad, lbt = data["uplift_by_type"], data["uplift_by_label"], data["uplift_by_cadence"], data["label_by_type"]
    opp, mom, wk, cov, chk = data["opportunity"], data["momentum"], data["weekly_series"], data["coverage"], data["checks"]
    arts, tl, mk = data["artists"], data["timeline"], data["markers"]
    series, markers, spk = {}, {}, {}
    for r in tl: series.setdefault(r["artist_id"], []).append((r["view_date"], r["views"]))
    for r in mk: markers.setdefault(r["artist_id"], []).append(r)
    for r in wk: spk.setdefault(r["artist_id"], []).append(r["views"])
    kpis = [(f'{summ["median_uplift"]}×', "median first-week uplift"), (f'{summ["pct_meaningful_lift"]:.0f}%', "releases with a meaningful lift (≥1.25×)"),
            (f'{summ["analysable_releases"]} / {summ["releases"]}', "releases analysed / in scope"), (f'{summ["artists"]}', "artists tracked"),
            (f'{summ["median_half_life_days"]:.0f} days', "median time to fade halfway")]
    pair = {(r["label_group"], r["record_type"]): r for r in lbt}
    groups = sorted({r["label_group"] for r in lbt}); types = ["single", "ep", "album"]
    lbt_html = "<div class='tw'><table><tr><th>Label group</th>" + "".join(f"<th class='n'>{t}</th>" for t in types) + "</tr>" + "".join(
        f"<tr><td>{E(g)}</td>" + "".join((f"<td class='n'>{pair[(g, t)]['median_uplift']:.2f}× <span class='dim'>(n={pair[(g, t)]['n_releases']})</span></td>" if (g, t) in pair else "<td class='n dim'>–</td>") for t in types) + "</tr>" for g in groups) + "</table></div>"
    opts = "".join(f'<option value="{a["artist_id"]}">{E(a["artist_name"])}</option>' for a in arts)
    tls = "".join(f'<div class="tlb" id="tl{a["artist_id"]}"{"" if i == 0 else " hidden"}>{timeline_svg(series.get(a["artist_id"], []), markers.get(a["artist_id"], []))}</div>' for i, a in enumerate(arts))
    growth = [r for r in opp if r["segment"] == "Growth opportunity"]
    growth_html = "".join(f"<tr><td>{E(r['artist_name'])}</td><td class='n'>{r['nb_fan']:,}</td><td class='n'>{int(r['avg_daily_views_90d']):,}</td><td class='n'>{r['views_per_1k_fans']}</td></tr>" for r in growth) or "<tr><td colspan='4' class='dim'>No artists in this segment.</td></tr>"
    def mom_rows(rs): return "".join(f"<tr><td>{E(r['artist_name'])}</td><td class='n'>{r['last_28d']:,}</td><td class='n'>{r['momentum_pct']:+.1f}%</td><td>{spark(spk.get(r['artist_id'], []))}</td></tr>" for r in rs)
    cov_html = "".join(f"<tr><td>{E(r['metric'])}</td><td class='n'>{r['value']}</td></tr>" for r in cov)
    chk_html = "".join(f"<tr><td>{E(r['check_name'])}</td><td>{r['severity']}</td><td class='n {'ok' if r['status'] == 'pass' else ('bad' if r['status'] == 'FAIL' else 'warn')}'>{r['status']} ({r['failing_rows']})</td></tr>" for r in chk)
    now = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Release Impact Tracker</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><div class="wrap">
<header><h1>Release Impact Tracker</h1><p class="sub">How do releases move audience attention, and where is there room to grow? Built for a label analytics team brief. Data from {summ["data_from"]} to {summ["data_to"]}. Refreshed {now}.</p><span class="banner">{E(mode_label)}</span></header>
<div class="kpis">{"".join(f'<div class="kpi"><b>{v}</b><span>{E(l)}</span></div>' for v, l in kpis)}</div>
<h2>What moves attention?</h2><p class="lead">First-week uplift is average daily pageviews in days 0 to 6 divided by the average of the 28 days before release. A value of 1.5× means 50% more attention than usual. Bars run from the 1.0× baseline to the median; the bracket underneath shows the middle half of releases.</p>
<div class="grid3">{bar_panel(typ, "By release type", "Albums, EPs and singles.")}{bar_panel(lab, "By label group", "Careful: label groups have different release-type mixes (see table below).")}{bar_panel(cad, "By release cadence", "Releases in the 60 days before this one.")}</div>
<div class="card" style="margin-top:12px"><h3>Labels compared within each release type</h3>{lbt_html}<p class="dim">Comparing like with like removes the effect of release-type mix. Median uplift, with number of releases.</p></div>
<h2>Attention timeline</h2><p class="lead">Daily pageviews (thin line) and 7-day average (bold). Vertical markers are releases: solid white = album, grey = EP, dashed = single. Hover a marker for its measured uplift.</p>
<div class="card"><select id="artistSel" aria-label="Choose an artist">{opts}</select>{tls}<p class="legend">Marker style shows release type. Release markers are shown for the last 12 months of data.</p></div>
<h2>Where is attention ahead of the fan base?</h2><p class="lead">Artists with above-median attention but a below-median Deezer fan base are candidates for audience growth work: people are looking, but have not yet become fans.</p>
<div class="two"><div class="card">{scatter_svg(opp)}</div><div class="card"><h3>Growth opportunities</h3><div class="tw"><table><tr><th>Artist</th><th class="n">Fans</th><th class="n">Views/day</th><th class="n">Views per 1k fans</th></tr>{growth_html}</table></div></div></div>
<h2>Weekly momentum</h2><p class="lead">The last 28 days against the 28 days before. Sparkline shows the last 8 weeks.</p>
<div class="two"><div class="card"><h3>Biggest risers</h3><div class="tw"><table><tr><th>Artist</th><th class="n">28-day views</th><th class="n">Change</th><th>8 weeks</th></tr>{mom_rows(mom[:5])}</table></div></div>
<div class="card"><h3>Biggest fallers</h3><div class="tw"><table><tr><th>Artist</th><th class="n">28-day views</th><th class="n">Change</th><th>8 weeks</th></tr>{mom_rows(list(reversed(mom[-5:])))}</table></div></div></div>
<h2>Data quality and limitations</h2><div class="two"><div class="card"><h3>Coverage</h3><div class="tw"><table>{cov_html}</table></div><h3 style="margin-top:22px">Automated checks</h3><div class="tw"><table><tr><th>Check</th><th>Severity</th><th class="n">Result (rows)</th></tr>{chk_html}</table></div></div>
<div class="card"><h3>Read this before using the numbers</h3><ul>{"".join(f"<li>{l}</li>" for l in LIMITS)}</ul></div></div>
</div><script>document.getElementById('artistSel').addEventListener('change',function(e){{document.querySelectorAll('.tlb').forEach(function(b){{b.hidden=b.id!=='tl'+e.target.value}})}});</script></body></html>"""
