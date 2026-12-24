"""Data files for the page: every stop in order, other names of the big cities, a light coastline."""
import json, re, unicodedata, gzip
import numpy as np, pandas as pd
from schedule import t, knots
n = len(t); print("first", t.iloc[0][["name", "cc", "tz", "clock"]].tolist(), "last", t.iloc[-1][["name", "cc", "tz", "clock"]].tolist())
import geonamescache, os
raw = {v["geonameid"]: v for v in json.load(open(os.path.join(os.path.dirname(geonamescache.__file__), "data", "cities1000.json"), encoding="utf-8")).values()}
x, y = np.round(t.lon.values * 100).astype(int), np.round(t.lat.values * 100).astype(int); dx, dy = np.diff(x, prepend=0), np.diff(y, prepend=0)
def p3(p): e = max(0, int(np.floor(np.log10(p))) - 1); m = int(round(p / 10 ** e)); return f"{m}{e}" if m < 100 else f"{m // 10}{e + 1}"
# Benin: the communes are shown with their official spelling; GeoNames' own spelling still works in the search
OFFICIAL = {"Semi": "Sèmè-Kpodji", "Péhonko": "Péhunco", "Kopargo": "Copargo", "Djakotomé": "Djakotomey", "Toukountouna": "Toucountouna", "Ndali": "N’Dali", "Adjaouèrè": "Adja-Ouèrè", "Missérété": "Akpro-Missérété", "Zé": "Zè", "Cové": "Covè", "Savé": "Savè", "Banté": "Bantè", "Ouessé": "Ouèssè", "Comé": "Comè", "Pobé": "Pobè", "Bembèrèkè": "Bembéréké", "Godomè": "Godomey"}
t["shown"] = [OFFICIAL.get(a, a) if c == "BJ" else a for a, c in zip(t.name, t.cc)]
rows, cc, of = [], None, None; assert not t.name.str.contains(";").any()
for i, r in enumerate(t.itertuples()):
    a = [r.shown, dx[i], dy[i], p3(r.pop)]
    if r.cc != cc or r.off != of: a += [r.cc, f"{r.off:g}"]; cc, of = r.cc, r.off
    rows.append(";".join(map(str, a)))
open("../towns.json", "w", encoding="utf-8").write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]")
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", s.lower().replace("œ", "oe").replace("æ", "ae").replace("ß", "ss").replace("ø", "o").replace("ł", "l").replace("đ", "d")).encode("ascii", "ignore").decode()).strip()
alt = []; AF = set("BJ TG GH NG SN CM CD BF ML NE GN GW SL LR GM MR CV TD CF GA CG GQ ST AO RW BI UG KE TZ SO DJ ER ET SD SS MG KM SC MU MW MZ ZM ZW BW NA LS SZ".split()); SHORT = {c for c in AF if (t.cc == c).sum() < 600}
for i, r in enumerate(t.itertuples()):
    if r.pop < 250000 and r.cc not in SHORT: continue
    s = {norm(a) for a in raw[r.id]["alternatenames"] + [r.name] if all(ord(c) < 0x250 for c in a) and len(a) < 26}; s = {a for a in s if len(a) > 3 and not a.startswith(norm(r.shown)) and not norm(r.shown).startswith(a + " ")}
    if s: alt.append(f"{i};" + "|".join(sorted(s)))
open("../names.json", "w").write("[\n" + ",\n".join(json.dumps(a) for a in alt) + "\n]")
T = json.load(open("land-50m.json")); sc, tr = T["transform"]["scale"], T["transform"]["translate"]; out = []
def dp(p, e):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; d = b - a; L = np.hypot(*d); q = np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / L if L > 1e-9 else np.hypot(*(p - a).T); k = int(q.argmax())
    return np.vstack([dp(p[:k + 1], e)[:-1], dp(p[k:], e)]) if q[k] > e else np.array([a, b])
for arc in T["arcs"]:
    p = np.cumsum(np.array(arc), 0) * sc + tr
    if np.ptp(p[:, 0]) + np.ptp(p[:, 1]) < .6: continue
    q = np.round(dp(p, .06) * 20).astype(int); q[1:] = np.diff(q, axis=0); out.append(q.ravel().tolist())
open("../coast.json", "w").write("[\n" + ",\n".join(json.dumps(a, separators=(",", ":")) for a in out) + "\n]")
for f in ("towns", "names", "coast"): b = open(f"../{f}.json", "rb").read(); print(f, len(b) // 1024, "KB,", len(gzip.compress(b)) // 1024, "KB compressed")
print("alt towns", len(alt), "coast points", sum(len(a) for a in out) // 2); print("knots", [(int(a), round(float(b), 6)) for a, b in knots])
