"""Render dashboard sebagai HTML statis murni (tanpa JavaScript) agar jalan di semua browser."""
from html import escape as e
from datetime import datetime, timezone, timedelta

CSS = """:root{--c:#1b1433;--ac:#00ff85;--mu:#9a93b8}*{box-sizing:border-box}
body{margin:0;font:14px system-ui,sans-serif;background:#0f0a1f;color:#eee}
header{padding:14px 16px;background:linear-gradient(90deg,#37003c,#1b1433);border-bottom:2px solid var(--ac)}
h1{margin:0;font-size:19px}small,.mu{color:var(--mu)}
nav{position:sticky;top:0;background:#0f0a1f;display:flex;gap:6px;overflow-x:auto;padding:8px 12px;z-index:5}
nav a{white-space:nowrap;background:var(--c);color:#eee;text-decoration:none;border:1px solid #3a2f63;padding:6px 11px;border-radius:8px}
main{padding:0 12px 40px}h2{margin:22px 0 8px;color:var(--ac);font-size:17px;scroll-margin-top:50px}h3{margin:14px 0 6px}
.w{overflow-x:auto}table{width:100%;border-collapse:collapse;background:var(--c);font-size:13px}
th,td{padding:6px 8px;text-align:left;border-bottom:1px solid #2b2250;vertical-align:top}th{color:var(--mu);background:#241a45}
.t{display:inline-block;background:#2b2250;border-radius:5px;padding:1px 6px;margin:1px;font-size:12px;color:#cfc8ee}
.w1{background:#4a1530;color:#ffb3c4}.g{background:#0d4a33;color:#9dffcf}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.card{background:var(--c);padding:10px;border-radius:10px;border:1px solid #2b2250}.big{font-size:20px;color:var(--ac);font-weight:700}
.up{color:var(--ac)}.dn{color:#ff4d6d}details{margin-top:12px}summary{cursor:pointer;color:var(--ac)}"""


def tags(p):
    out = []
    for n in p["notes"]:
        c = "w1" if any(k in n for k in ("RISIKO", "BLANK", "berat", "regresi")) else "g" if any(k in n for k in ("mudah", "DOUBLE", "panas", "naik", "potensi")) else ""
        out.append(f'<span class="t {c}">{e(n)}</span>')
    return "".join(out)


def fx(p):
    return "".join(f'<span class="t">{e(x)}</span>' for x in p["fix"])


def table(rows, cols):
    h = "".join(f"<th>{c}</th>" for c, _ in cols)
    b = "".join("<tr>" + "".join(f"<td>{f(r)}</td>" for _, f in cols) + "</tr>" for r in rows)
    return f'<div class="w"><table><tr>{h}</tr>{b}</table></div>'


BASE = [("Pemain", lambda p: f'<b>{e(p["name"])}</b> <span class="mu">{p["team"]} {p["pos"]}</span>'),
        ("£", lambda p: p["price"]), ("Own%", lambda p: p["own"]), ("Form", lambda p: p["form"]),
        ("xGI/90", lambda p: p["xgi90"]), ("Skor", lambda p: f'<b>{p["score"]}</b>'),
        ("Fixture", fx), ("Analisa", tags)]


def news_html():
    import json
    from pathlib import Path
    f = Path(__file__).parent / "news.json"
    if not f.exists():
        return ""
    n = json.loads(f.read_text())
    ul = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    return (f'<h2 id="berita">Berita &amp; konsensus ahli</h2><p class="mu">Dikumpulkan manual: {e(n["updated"])}. Tidak ikut update otomatis.</p>'
            f'<h3>Konsensus</h3>{ul(n["konsensus"])}<h3>Team news</h3>{ul(n["berita"])}<p class="mu">Sumber: {e(", ".join(n["sumber"]))}</p>')


def render(D):
    P = D["players"]
    ok = [p for p in P if p["avail"] >= .75]
    top = lambda pos, n: [p for p in ok if p["pos"] == pos][:n]
    dl = datetime.fromisoformat(D["deadline"].replace("Z", "+00:00"))
    wib = (dl + timedelta(hours=7)).strftime("%d %b %Y %H:%M WIB")
    gen = (datetime.fromisoformat(D["generated"]) + timedelta(hours=7)).strftime("%d %b %H:%M WIB")
    s = [f'<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FPL Dashboard</title><style>{CSS}</style></head><body>',
         f'<header><h1>⚽ FPL Dashboard</h1><small>GW{D["gw"]} • Deadline {wib} • Data: {gen}</small></header>',
         '<nav>' + "".join(f'<a href="#{i}">{t}</a>' for i, t in [("ringkas", "Ringkasan"), ("berita", "Berita"), ("captain", "Captain"), ("transfer", "Transfer In"), ("diff", "Differential"), ("harga", "Harga"), ("tim", "Tim Saya"), ("semua", "Semua")]) + '</nav><main>']
    s.append(f'<h2 id="ringkas">Top pick per posisi ({D["horizon"]} GW ke depan)</h2><div class="cards">')
    for pos in ("GKP", "DEF", "MID", "FWD"):
        s.append(f'<div class="card"><h3>{pos}</h3>' + "".join(f'<div><b>{e(p["name"])}</b> <span class="mu">{p["team"]} £{p["price"]}</span> <span class="up">{p["score"]}</span></div>' for p in top(pos, 4)) + '</div>')
    s.append('</div><p class="mu">Skor = form 30% + poin/game 20% + xGI/90 25% + ICT 10% + jadwal 25%, disesuaikan menit &amp; kebugaran. Bukan jaminan; cek konferensi pers sebelum deadline.</p>')
    cap = sorted([p for p in ok if p["pos"] in ("MID", "FWD")], key=lambda p: -p["xp"])[:12]
    s.append(news_html())
    s.append('<h2 id="captain">Kandidat Captain</h2><p class="mu">xP = poin dasar (ppg, form, ep) × pengali lawan (kekuatan serang kita vs kebocoran lawan, kandang/tandang, kekuatan umum lawan). x&gt;1 = lawan menguntungkan, x&lt;1 = lawan menyulitkan.</p>' + table(cap, [("Pemain", BASE[0][1]), ("xP", lambda p: p["xp"]), ("Form", lambda p: p["form"]), ("Own%", lambda p: p["own"]), ("Fixture", fx), ("Catatan", tags)]))
    s.append('<h2 id="transfer">Transfer In</h2>' + "".join(f"<h3>{pos}</h3>" + table(top(pos, 6), BASE) for pos in ("GKP", "DEF", "MID", "FWD")))
    s.append('<h2 id="diff">Differential (own &lt; 8%)</h2>' + table([p for p in ok if p["own"] < 8][:20], BASE))
    rise = sorted(P, key=lambda p: -(p["tin"] - p["tout"]))
    hc = lambda c: [("Pemain", BASE[0][1]), ("£", lambda p: p["price"]), ("Net transfer", lambda p: f'<span class="{c}">{p["tin"]-p["tout"]:,}</span>'), ("Harga musim ini", lambda p: f'{p["ccs"]/10:+.1f}')]
    s.append('<h2 id="harga">Potensi harga naik</h2>' + table(rise[:12], hc("up")) + '<h3>Potensi turun</h3>' + table(rise[-12:][::-1], hc("dn")) + '<p class="mu">Perkiraan kasar dari net transfer.</p>')
    m = D.get("mine")
    s.append('<h2 id="tim">Tim Saya</h2>')
    if not m:
        s.append("<p>Isi team_id di config.json.</p>")
    elif m.get("error"):
        s.append(f'<p class="t w1">Gagal: {e(m["error"])}</p>')
    else:
        s.append(f'<p><b>{e(m["name"])}</b> <span class="mu">{e(m["manager"])} • rank {m["rank"]:,} • {m["points"]} pts • bank £{m["bank"]}m</span></p><p>Saran captain (xP tertinggi): <b>{e(m["captain_pick"])}</b></p><h3>Saran transfer</h3>')
        s.append(table(m["sugg"], [("Keluar", lambda x: e(x["out"])), ("Masuk", lambda x: f'<b>{e(x["into"]["name"])}</b> {x["into"]["team"]} £{x["into"]["price"]}'), ("Gain", lambda x: f'<span class="up">+{x["gain"]}</span>'), ("Alasan", lambda x: tags(x["into"]) + fx(x["into"]))]) if m["sugg"] else "<p>Tidak ada upgrade jelas.</p>")
        s.append("<h3>Skuad</h3>" + table(m["squad"], [("", lambda p: "XI" if p["starter"] else "Bench"), ("Pemain", lambda p: f'<b>{e(p["name"])}</b>{" (C)" if p["cap"] else " (VC)" if p["vc"] else ""} <span class="mu">{p["team"]} {p["pos"]}</span>'), ("Skor", lambda p: p["score"]), ("Fixture", fx), ("Catatan", tags)]))
    s.append(f'<h2 id="semua">Semua pemain (top 100)</h2>' + table(P[:100], BASE))
    s.append('</main></body></html>')
    return "".join(s)
