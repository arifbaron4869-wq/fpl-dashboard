#!/usr/bin/env python3
"""Rebuild dashboard hanya saat deadline GW berikutnya tinggal <= 3 jam
dan data belum dibangun dalam jendela itu. --force untuk paksa."""
import json, sys, subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

R = Path(__file__).parent
WINDOW = timedelta(hours=3)
d = json.loads((R / "data.json").read_text()) if (R / "data.json").exists() else None
now = datetime.now(timezone.utc)
run = "--force" in sys.argv or d is None
if d and not run:
    dl = datetime.fromisoformat(d["deadline"].replace("Z", "+00:00"))
    gen = datetime.fromisoformat(d["generated"])
    if gen.tzinfo is None:
        gen = gen.replace(tzinfo=timezone.utc)
    run = dl > now and dl - now <= WINDOW and gen < dl - WINDOW
if run:
    subprocess.run([sys.executable, str(R / "build.py")], check=True)
else:
    print("skip: belum masuk jendela 3 jam sebelum deadline")
