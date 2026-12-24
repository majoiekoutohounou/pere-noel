"""Poster (land-50m.json comes from the npm package world-atlas).
The world as a Christmas bauble: one unbroken string of lights through 147,260 towns. python3 globe.py out.png [scale]"""
import json, subprocess, sys
import cairocffi as cairo, cv2, numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
W, H = 3600, 4500; CX, CY, R, DIST = 1800, 1880, 1430, 5.2; LAT0, LON0 = np.radians(17), np.radians(2)
BG0, BG1 = np.array([92, 14, 26.]), np.array([26, 4, 10.]); GOLD, PALE, INK = (255, 200, 104), (255, 232, 178), (250, 240, 224)
t = pd.read_pickle("data/timed.pkl")
def xyz(lon, lat): a, b = np.radians(lon), np.radians(lat); return np.column_stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)])
f = np.array([np.cos(LAT0) * np.cos(LON0), np.cos(LAT0) * np.sin(LON0), np.sin(LAT0)]); e = np.array([-np.sin(LON0), np.cos(LON0), 0]); u = np.cross(f, e)
def view(p, lift=0.0):
    q = p * (1 + np.asarray(lift))[..., None] if np.ndim(lift) else p * (1 + lift); z = q @ f; s = R * np.sqrt(DIST ** 2 - 1) / (DIST - z)          # the rim of the ball stays exactly at R
    return np.column_stack([CX + (q @ e) * s, CY - (q @ u) * s]), z
p = np.vstack([[0, 0, 1.], xyz(t.lon.values, t.lat.values), [0, 0, 1.]]); xy, z = view(p); front = z > 1 / DIST
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
def layer(draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); draw(c); s.flush()
    b = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride())[:, :W * 4].reshape(H, W, 4); return b[:, :, 2::-1].copy(), b[:, :, 3].copy()
seg = np.hypot(*(xy[1:] - xy[:-1]).T); ang = 2 * np.arcsin(np.clip(np.linalg.norm(p[1:] - p[:-1], axis=1) / 2, 0, 1)); long = ang > np.radians(1.6)
def strokes(c, side, col, wide, lo, hi, a):
    j = np.nonzero(~long & (front[:-1] == side) & (front[1:] == side))[0]; w = np.clip(seg[j] * wide, lo, hi); lev = np.round(np.log(w / lo) / np.log(1.18)).astype(int)
    c.set_source_rgba(*[v / 255 for v in col], a)
    for l in np.unique(lev):
        c.set_line_width(lo * 1.18 ** l)
        for i in j[lev == l]: c.move_to(*xy[i]); c.line_to(*xy[i + 1])
        c.stroke()
def flights(c, side, col, a, w):
    c.set_source_rgba(*[v / 255 for v in col], a); c.set_line_width(w)
    for i in np.nonzero(long)[0]:
        n = max(6, int(ang[i] / np.radians(1.2))); k = np.linspace(0, 1, n + 1)[:, None]; q = (np.sin((1 - k) * ang[i]) * p[i] + np.sin(k * ang[i]) * p[i + 1]) / np.sin(ang[i]); hgt = np.sin(np.pi * k[:, 0]) * min(.10, ang[i] * .16); s, zz = view(q, hgt); ok = (zz > 1 / DIST) == side
        for m in range(n):
            if ok[m] and ok[m + 1]: c.move_to(*s[m]); c.line_to(*s[m + 1])
    c.stroke()
near = np.minimum(np.r_[seg, 99], np.r_[99, seg])
def bulbs(c, side, col, wide, lo, hi, a):
    c.set_source_rgba(*[v / 255 for v in col], a); j = np.nonzero(front == side)[0]; r = np.clip(near[j] * wide, lo, hi)
    for i, q in zip(j, r): c.new_sub_path(); c.arc(xy[i, 0], xy[i, 1], q, 0, 6.2832)
    c.fill()
back, ba = layer(lambda c: (strokes(c, False, (206, 92, 58), .30, .9, 2.6, .8), flights(c, False, (206, 92, 58), .5, 2)))
thread, ta = layer(lambda c: (strokes(c, True, GOLD, .24, .85, 3.0, .95), flights(c, True, GOLD, .62, 2.6)))
bulb, ua = layer(lambda c: bulbs(c, True, PALE, .30, .85, 6.2, 1))
def land(c):
    T = json.load(open("land-50m.json")); sc, tr = T["transform"]["scale"], T["transform"]["translate"]; c.set_source_rgba(1, .72, .50, .34); c.set_line_width(2.2)
    for arc in T["arcs"]:
        q = np.cumsum(np.array(arc), axis=0) * sc + tr; s, zz = view(xyz(q[:, 0], q[:, 1])); ok = zz > 1 / DIST
        for m in range(len(q) - 1):
            if ok[m] and ok[m + 1]: c.move_to(*s[m]); c.line_to(*s[m + 1])
    c.stroke()
coast, ca = layer(land)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.clip(np.hypot((xx - CX) / 2600, (yy - CY) / 3000), 0, 1)[..., None]; bg = (BG0 * (1 - g) ** 1.25 + BG1 * (1 - (1 - g) ** 1.25)).astype(np.float32)
d = np.hypot(xx - CX, yy - CY) / R; ball = np.clip((1 - d) * R + .5, 0, 1)[..., None]; nz = np.sqrt(np.clip(1 - d ** 2, 0, 1)); lx, ly = (xx - CX) / R, (yy - CY) / R
img = bg.copy(); img = cv2.addWeighted(img, 1, back.astype(np.float32) * ball, .62, 0)                                        # the far side, seen through the glass
glass = (np.array([30, 5, 12.]) * (1 - nz[..., None]) + np.array([20, 3, 8.]) * nz[..., None]); img = img * (1 - ball * .62) + glass * ball * .62
rim = (np.clip(1 - nz, 0, 1) ** 3.2)[..., None] * ball; img += rim * np.array([190, 70, 50.]) * .75
rr, th = np.hypot(lx, ly), np.degrees(np.arctan2(-ly, lx)); win = 1 / (1 + np.exp(-(rr - .80) / .012)) / (1 + np.exp((rr - .885) / .012)) / (1 + np.exp(-(th - 112) / 1.6)) / (1 + np.exp((th - 152) / 1.6)); win = win[..., None] * ball; img += win * np.array([255, 205, 180.]) * .17
img = img.astype(np.float32)
def over(img, rgb, al, k=1.0): a = (al.astype(np.float32) / 255 * k)[..., None]; return img * (1 - a) + rgb.astype(np.float32) * k
img = over(img, coast, ca); lit = cv2.max(thread, bulb); small = cv2.resize(lit, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
glow = cv2.GaussianBlur(small, (0, 0), 3) * .55 + cv2.GaussianBlur(small, (0, 0), 16) * .50; img += cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR); img = over(over(img, thread, ta), bulb, ua)
# hanger: the same string comes down from the top of the picture to the pole, through the cap of the bauble
px, py = xy[0]; print("pole at", px.round(), py.round())
def cap(c):
    g = cairo.LinearGradient(px - 105, 0, px + 105, 0)
    for o, k in ((0, .42), (.22, 1), (.42, .62), (.66, .92), (1, .34)): g.add_color_stop_rgba(o, 1 * k, .78 * k, .42 * k, 1)
    c.set_source_rgba(1, .80, .44, 1); c.set_line_width(5); c.move_to(px, -10); c.line_to(px, py - 190); c.stroke()
    c.set_line_width(13); c.arc(px, py - 150, 42, 0, 6.2832); c.stroke(); c.set_source(g); c.rectangle(px - 88, py - 104, 176, 120); c.fill()
    c.save(); c.translate(px, py + 16); c.scale(1, .20); c.arc(0, 0, 88, 0, 6.2832); c.restore(); c.fill(); c.save(); c.translate(px, py - 104); c.scale(1, .20); c.arc(0, 0, 88, 0, 6.2832); c.restore(); c.set_source_rgba(1, .88, .60, 1); c.fill()
    c.set_source_rgba(.30, .10, .06, .55); c.set_line_width(4)
    for k in np.linspace(-70, 70, 8): c.move_to(px + k, py - 88); c.line_to(px + k, py + 22)
    c.stroke()
cp, cpa = layer(cap); sm = cv2.GaussianBlur(cv2.resize(cp, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 9) * .35; img = over(img + cv2.resize(sm, (W, H)), cp, cpa)
out = np.clip(img + np.random.default_rng(1).uniform(-.5, .5, (H, W, 1)).astype(np.float32), 0, 255).astype(np.uint8); im = Image.fromarray(out); dr = ImageDraw.Draw(im)
def font(name, size): q = subprocess.run(["fc-match", "-f", "%{file}|%{index}", name], capture_output=True, text=True).stdout.split("|"); return ImageFont.truetype(q[0], size, index=int(q[1]))
def fit(name, text, width): return font(name, int(200 * width / font(name, 200).getlength(text)))
def put(x, y, s_, f_, col=INK, a="la", gap=14, sw=0): dr.multiline_text((x, y), s_, font=f_, fill=col, anchor=a, spacing=gap, align="center" if a[0] == "m" else "left", stroke_width=sw, stroke_fill=(34, 5, 12))
sp = lambda n: f"{n:,}".replace(",", "\u202f"); n_ = len(t); ci, bj, fr = ((t.cc == k).sum() for k in ("CI", "BJ", "FR"))
num, lab, uni = font("Anton", 132), font("Fira Sans:medium", 66), font("Fira Sans:regular", 52)
calls = [(-6.0, 4.9, 1335, 2520, "Côte d’Ivoire", ci), (2.1, 6.3, 1885, 2520, "Bénin", bj)]
sh = Image.new("L", (W, H), 0); q = ImageDraw.Draw(sh)
for _, _, x0, y0, *_ in calls: q.ellipse([x0 - 270, y0 - 30, x0 + 270, y0 + 330], fill=235)
sh = Image.fromarray(cv2.GaussianBlur(np.array(sh), (0, 0), 46)); im.paste(Image.new("RGB", (W, H), (34, 5, 13)), (0, 0), sh); dr = ImageDraw.Draw(im)
for lon, lat, x0, y0, name, value in calls:
    (x, y), = view(xyz([lon], [lat]))[0]; dr.line([(x, y), (x0, y0 - 14)], fill=INK, width=6); put(x0, y0, name, lab, INK, "ma"); put(x0, y0 + 74, sp(value), num, GOLD, "ma"); put(x0, y0 + 246, "lieux sur sa liste", uni, INK, "ma")
l1, l2 = "VOILÀ POURQUOI LE PÈRE NOËL", "N’EST JAMAIS PASSÉ CHEZ TOI."; big = fit("Anton", l1, 3260); big2 = fit("Anton", l2, 3260)
put(170, 3735, l1, big, INK, "ls"); put(170, 4066, l2, big2, GOLD, "ls")
tx = font("Fira Sans:regular", 84); body = f"J’ai calculé sa tournée : {sp(n_)} villes et villages, un seul fil, une seule nuit.\nSa liste vient d’une base mondiale. Pas de population renseignée, pas de cadeaux."
put(170, 4108, body, tx, INK, gap=18); print("text width", max(tx.getlength(k) for k in body.split("\n")), "of 3260")
sm_ = font("Fira Sans:regular", 42); put(170, 4346, "Données : GeoNames (CC BY 4.0), lieux de 1 000 habitants ou plus dont la population est renseignée.\nPassage entre 21 h et 5 h, heure locale. Les lieux sont réels, la tournée est calculée, le Père Noël est supposé.", sm_, (222, 188, 170), gap=8)
put(3430, 4366, "Majoie Koutohounou", font("Fira Sans:medium", 68), INK, "ra")
im.save(sys.argv[1]); im.resize((2160, 2700), Image.LANCZOS).save(sys.argv[1].rsplit(".", 1)[0] + ".jpg", quality=93, subsampling=0); print("towns", n_, "CI", ci, "BJ", bj, "FR", fr)
