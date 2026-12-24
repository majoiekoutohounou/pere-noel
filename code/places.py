"""Step 1. Which places, in which time zone, and in what order.

Input: cities1000.json from the Python package geonamescache 3.0.2 (GeoNames, CC BY 4.0).
Output: data/route.pkl, one row per stop, in the order of the round.
"""
import datetime as dt, json, os, subprocess, tempfile, zoneinfo
import geonamescache, numpy as np, pandas as pd

src = os.path.join(os.path.dirname(geonamescache.__file__), "data", "cities1000.json")
rows = [(v["geonameid"], v["name"], v["countrycode"], v["population"], v["longitude"], v["latitude"], v["timezone"], v["admin1code"]) for v in json.load(open(src, encoding="utf-8")).values()]
t = pd.DataFrame(rows, columns=["id", "name", "cc", "pop", "lon", "lat", "tz", "adm"])
t = t[t["pop"] >= 1000].drop_duplicates(["lon", "lat"]).reset_index(drop=True)              # no population on file, no presents
u = dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc)
t["off"] = t.tz.map({z: u.astimezone(zoneinfo.ZoneInfo(z)).utcoffset().total_seconds() / 3600 for z in t.tz.unique()})
t = t.sort_values("off", ascending=False, kind="stable").reset_index(drop=True); t["zone"] = t.off.map({z: i for i, z in enumerate(sorted(t.off.unique(), reverse=True))})
b = np.zeros(len(t), dtype=[("lon", "<f4"), ("lat", "<f4"), ("z", "<i4")]); b["lon"], b["lat"], b["z"] = t.lon, t.lat, t.zone
with tempfile.TemporaryDirectory() as d:
    with open(d + "/in.bin", "wb") as f: f.write(np.int32(len(t)).tobytes()); f.write(b.tobytes())
    subprocess.run(["./route", d + "/in.bin", d + "/out.bin"], check=True); o = np.fromfile(d + "/out.bin", "<i4")
assert len(np.unique(o)) == len(t); os.makedirs("data", exist_ok=True); t.iloc[o].reset_index(drop=True).to_pickle("data/route.pkl"); print(len(t), "places")
