"""When does he pass? The smoothest pace that keeps every town between 9 pm and 5 am, local time."""
import numpy as np, pandas as pd
t = pd.read_pickle("data/route.pkl"); n = len(t); lo = 21 - t.off.values; hi = 29 - t.off.values      # hours, UTC, from 24 December 00:00
L = np.maximum.accumulate(lo); U = np.minimum.accumulate(hi[::-1])[::-1]; assert (L <= U).all()
x = np.arange(n, dtype=float); T = np.zeros(n); i, ti = 0, L[0]; T[0] = ti; knots = [(0, ti)]
while i < n - 1:                                                     # taut string between the two staircases
    dx = x[i + 1:] - i; up = np.minimum.accumulate((U[i + 1:] - ti) / dx); dn = np.maximum.accumulate((L[i + 1:] - ti) / dx)
    bad = np.nonzero(dn > up)[0]
    if len(bad) == 0: j, s = n - 1, np.clip((U[-1] - ti) / dx[-1], dn[-1], up[-1]); T[i:] = ti + s * (x[i:] - i); knots.append((j, T[-1])); break
    b = bad[0]; prev_up, prev_dn = up[b - 1], dn[b - 1]
    if (L[i + 1 + b] - ti) / dx[b] > prev_up: k = i + 1 + int(np.nonzero((U[i + 1:i + 1 + b] - ti) / dx[:b] <= prev_up + 1e-12)[0][-1]); s = prev_up
    else: k = i + 1 + int(np.nonzero((L[i + 1:i + 1 + b] - ti) / dx[:b] >= prev_dn - 1e-12)[0][-1]); s = prev_dn
    T[i:k + 1] = ti + s * (x[i:k + 1] - i); i, ti = k, T[k]; knots.append((k, ti))
assert (T >= lo - 1e-6).all() and (T <= hi + 1e-6).all() and (np.diff(T) > 0).all()
t["utc"] = T; t["local"] = T + t.off.values
def hm(h): m = int(round(h * 60)) % 1440; return f"{m // 60:02d} h {m % 60:02d}"
t["clock"] = [hm(h) for h in t.local]
if __name__ == "__main__":
    t.to_pickle("data/timed.pkl"); print("from", hm(T[0]), "UTC to", hm(T[-1]), "UTC:", round(T[-1] - T[0], 1), "h")
    for (a, ta), (b, tb) in zip(knots, knots[1:]): print(f"{(b - a) / (tb - ta) / 3600:.2f} towns per second from town {a} to {b}")
    r = np.radians(t[["lon", "lat"]].values); p = np.column_stack([np.cos(r[:, 1]) * np.cos(r[:, 0]), np.cos(r[:, 1]) * np.sin(r[:, 0]), np.sin(r[:, 1])]); d = 2 * np.arcsin(np.linalg.norm(np.diff(p, axis=0), axis=1) / 2) * 6371
    print("km", round(d.sum()), "times Earth-Moon", round(d.sum() / 384400, 2), "average km/h", round(d.sum() / (T[-1] - T[0])), "longest jump", round(d.max()))
    for n_, c in (("Cotonou", "BJ"), ("Porto-Novo", "BJ"), ("Banigbé", "BJ"), ("Parakou", "BJ"), ("Natitingou", "BJ"), ("Paris", "FR"), ("Lyon", "FR"), ("Marseille", "FR"), ("Abidjan", "CI"), ("Lagos", "NG"), ("Lomé", "TG"), ("Dakar", "SN"), ("Montréal", "CA"), ("New York City", "US"), ("Tokyo", "JP"), ("Sydney", "AU"), ("London", "GB")):
        q = t[(t.name == n_) & (t.cc == c)].sort_values("pop", ascending=False).head(1); print(n_, q.clock.values, end="; ")
