#!/usr/bin/env python3
"""Tarik data FPL resmi, analisa pemain, hasilkan docs/index.html (statis).
Pakai: python3 build.py [--team-id 12345]  (atau isi config.json)"""
import json, sys, time, argparse, statistics, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
API = "https://fantasy.premierleague.com/api/"
POS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "Mozilla/5.0"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            if i == 2:
                raise
            time.sleep(2)


def zs(vals):
    m = statistics.mean(vals)
    s = statistics.pstdev(vals) or 1
    return [(v - m) / s for v in vals]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team-id", type=int)
    a = ap.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text()) if (ROOT / "config.json").exists() else {}
    team_id = a.team_id or cfg.get("team_id")
    horizon = cfg.get("horizon", 5)

    b = get("bootstrap-static/")
    fx = get("fixtures/")
    events = b["events"]
    nxt = next((e for e in events if e["is_next"]), None) or next(e for e in events if e["is_current"])
    cur = next((e for e in events if e["is_current"]), None)
    gw = nxt["id"]
    teams = {t["id"]: t for t in b["teams"]}

    # Fixtures ke depan per tim
    upcoming = {t: [] for t in teams}
    for f in fx:
        if f["event"] and gw <= f["event"] < gw + horizon:
            upcoming[f["team_h"]].append((f["event"], teams[f["team_a"]]["short_name"], f["team_h_difficulty"], True))
            upcoming[f["team_a"]].append((f["event"], teams[f["team_h"]]["short_name"], f["team_a_difficulty"], False))
    nextgw_cnt = {t: sum(1 for x in v if x[0] == gw) for t, v in upcoming.items()}

    els = [e for e in b["elements"] if e["minutes"] > 0 or e["status"] == "a"]
    els = [e for e in els if e["minutes"] >= 90]
    f = lambda e, k: float(e[k] or 0)
    form = zs([f(e, "form") for e in els])
    ppg = zs([f(e, "points_per_game") for e in els])
    xgi = zs([f(e, "expected_goal_involvements_per_90") + (f(e, "expected_goals_conceded_per_90") * -0.15 if e["element_type"] <= 2 else 0) for e in els])
    ict = zs([f(e, "ict_index") / max(e["minutes"], 1) * 90 for e in els])

    out = []
    for i, e in enumerate(els):
        t = e["team"]
        fl = upcoming[t]
        avg_fdr = statistics.mean([x[2] for x in fl]) if fl else 3
        fix_score = (3 - avg_fdr) / 1.0 + 0.4 * (nextgw_cnt[t] - 1)  # DGW bonus, BGW penalti
        # keandalan menit
        mins_rel = min(e["minutes"] / (max(cur["id"] if cur else 1, 1) * 90), 1)
        chance = e["chance_of_playing_next_round"]
        avail = 1.0 if chance is None else chance / 100
        if e["status"] in ("i", "u", "s"):
            avail = 0 if chance is None else avail
        raw = 0.30 * form[i] + 0.20 * ppg[i] + 0.25 * xgi[i] + 0.10 * ict[i] + 0.25 * fix_score * 1.0
        score = (raw + 1.0 * (mins_rel - 0.6)) * avail
        # expected poin kasar GW depan (utk captain)
        xp = f(e, "ep_next") * (0.5 + 0.5 * avail) * (1 + 0.04 * (3 - (statistics.mean([x[2] for x in fl if x[0] == gw]) if nextgw_cnt[t] else 3)))
        price = e["now_cost"] / 10
        own = f(e, "selected_by_percent")
        notes = []
        if f(e, "form") >= 6: notes.append(f"form panas ({e['form']})")
        if avg_fdr <= 2.6: notes.append(f"jadwal {horizon} GW mudah (FDR {avg_fdr:.1f})")
        elif avg_fdr >= 3.6: notes.append(f"jadwal berat (FDR {avg_fdr:.1f})")
        if nextgw_cnt[t] >= 2: notes.append("DOUBLE GW")
        if nextgw_cnt[t] == 0: notes.append("BLANK GW")
        if f(e, "expected_goal_involvements_per_90") >= 0.5: notes.append(f"xGI/90 {f(e,'expected_goal_involvements_per_90'):.2f}")
        if e["goals_scored"] + e["assists"] > 0 and f(e, "expected_goal_involvements") and (e["goals_scored"] + e["assists"]) < f(e, "expected_goal_involvements") * 0.75:
            notes.append("underperform xGI (potensi naik)")
        if (e["goals_scored"] + e["assists"]) > f(e, "expected_goal_involvements") * 1.4 and e["element_type"] > 2:
            notes.append("overperform xGI (waspada regresi)")
        if avail < 1: notes.append(f"RISIKO CEDERA/ABSEN: {e['news'] or e['status']}")
        if e["transfers_in_event"] > 150000: notes.append("banyak ditransfer masuk")
        if e["cost_change_event"] > 0: notes.append("harga baru naik")
        out.append(dict(
            id=e["id"], name=e["web_name"], team=teams[t]["short_name"], pos=POS[e["element_type"]],
            price=price, own=own, form=f(e, "form"), ppg=f(e, "points_per_game"), pts=e["total_points"],
            xgi90=round(f(e, "expected_goal_involvements_per_90"), 2), mins=e["minutes"],
            score=round(score, 2), xp=round(xp, 2), fdr=round(avg_fdr, 2), avail=avail,
            fix=[f"{x[1]}({'H' if x[3] else 'A'})G{x[0]}:{x[2]}" for x in sorted(fl)],
            tin=e["transfers_in_event"], tout=e["transfers_out_event"], cc=e["cost_change_event"],
            ccs=e["cost_change_start"], news=e["news"], notes=notes,
            value=round(score / price, 3),
        ))
    out.sort(key=lambda x: -x["score"])

    # Tim saya
    mine = None
    if team_id:
        try:
            gwp = cur["id"] if cur else gw - 1
            en = get(f"entry/{team_id}/")
            pk = get(f"entry/{team_id}/event/{gwp}/picks/")
            idx = {p["id"]: p for p in out}
            allp = {e["id"]: e for e in b["elements"]}
            sq = []
            for p in pk["picks"]:
                d = idx.get(p["element"])
                if not d:
                    e = allp[p["element"]]
                    d = dict(id=e["id"], name=e["web_name"], team=teams[e["team"]]["short_name"], pos=POS[e["element_type"]], price=e["now_cost"] / 10, score=-9, xp=0, fdr=3, notes=["data menit minim"], own=0, form=0, avail=1, fix=[])
                sq.append(dict(d, mult=p["multiplier"], cap=p["is_captain"], vc=p["is_vice_captain"], starter=p["position"] <= 11))
            bank = pk["entry_history"]["bank"] / 10
            sqids = {s["id"] for s in sq}
            sugg = []
            for s in sorted(sq, key=lambda x: x["score"]):
                budget = s["price"] + bank
                cands = [p for p in out if p["pos"] == s["pos"] and p["id"] not in sqids and p["price"] <= budget and p["avail"] >= 0.75
                         and sum(1 for q in sq if q["team"] == p["team"] and q["id"] != s["id"]) < 3]
                if cands and cands[0]["score"] > s["score"] + 0.3:
                    sugg.append(dict(out=s["name"], out_score=s["score"], into=cands[0], gain=round(cands[0]["score"] - s["score"], 2)))
                if len(sugg) >= 5:
                    break
            sugg.sort(key=lambda x: -x["gain"])
            mine = dict(name=en["name"], manager=f"{en['player_first_name']} {en['player_last_name']}", rank=en["summary_overall_rank"],
                        points=en["summary_overall_points"], bank=bank, squad=sq, sugg=sugg,
                        captain_pick=max([s for s in sq if s["starter"]], key=lambda x: x["xp"])["name"])
        except Exception as ex:
            mine = dict(error=str(ex))

    data = dict(
        generated=datetime.now(timezone.utc).isoformat(timespec="minutes"),
        gw=gw, deadline=nxt["deadline_time"], horizon=horizon,
        players=out[:400], mine=mine,
        gws=[dict(id=e["id"], deadline=e["deadline_time"]) for e in events if e["id"] >= gw],
    )
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "data.json").write_text(json.dumps(data))
    tpl = (ROOT / "template.html").read_text()
    (ROOT / "docs" / "index.html").write_text(tpl.replace("__DATA__", json.dumps(data)))
    print(f"OK GW{gw}, deadline {nxt['deadline_time']}, {len(out)} pemain dianalisa")


if __name__ == "__main__":
    main()
