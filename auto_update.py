#!/usr/bin/env python3
"""Jalankan tiap jam via cron. Rebuild dashboard bila deadline GW berikutnya
dalam <= 24 jam (dan belum rebuild dalam 6 jam terakhir), atau --force."""
import json, sys, subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

R = Path(__file__).parent
d = json.loads((R / "data.json").read_text()) if (R / "data.json").exists() else None
now = datetime.now(timezone.utc)
run = "--force" in sys.argv or d is None
if d and not run:
    dl = datetime.fromisoformat(d["deadline"].replace("Z", "+00:00"))
    gen = datetime.fromisoformat(d["generated"])
    if dl < now:  # deadline lewat -> GW baru, refresh
        run = True
    elif dl - now <= timedelta(hours=24) and now - gen >= timedelta(hours=6):
        run = True
if run:
    subprocess.run([sys.executable, str(R / "build.py")], check=True)
else:
    print("skip")
