"""The night in 24 seconds, drawn by the page itself. python3 film.py stills | python3 film.py all"""
import base64, http.server, json, os, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); X, Y, FPS = 1080, 1350, 30
src = open(PAGE + "/index.html", encoding="utf-8").read(); BENIN = open(os.path.join(PAGE, "code", "benin.json")).read()
hook = """
/* film */
window.FILM = (() => {
  const o = document.createElement('canvas'), c = o.getContext('2d'); o.width = 1080; o.height = 1350;
  const g = {x: 540, y: 545, R: 432, w: 1080, h: 1350, dpr: 1};
  const S = (a, b, t) => { t = Math.max(0, Math.min(1, (t - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, f) => a + (b - a) * f;
  const D = 25, BJ = @BENIN.map(q => xyz(q[0], q[1])), idx = (n0) => names.findIndex((n, i) => n === n0 && cc[i] === 'BJ');
  const b0 = cc.indexOf('BJ'), stops = ['Parakou', 'Abomey', 'Cotonou', 'Porto-Novo'].map(idx);
  /* stop number for each second: fast around the world, slow over Benin, fast again */
  const A = 65770, B = 65975;
  const now = t => t < 1.4 ? N : t < 2.8 ? N * (1 - S(1.4, 2.8, t)) : t < 9.2 ? A * (f => f * .55 + .45 * f * f * (3 - 2 * f))((t - 2.8) / 6.4) : t < 14 ? A + (B - A) * ((t - 9.2) / 4.8) : t < 19.4 ? B + (N - B) * S(14, 19.4, t) : N;
  /* camera: longitude, latitude, zoom */
  const path = []; { let lo = aim(0).lon - 12, la = 10; for (let k = 0; k <= D * 30; k++) { const t = k / 30, p = aim(Math.min(N - 1, t < 2.8 ? 0 : now(t))), f = 1 - Math.exp(-1 / 30 * 2.1); lo += turn(lo, p.lon - 10) * f; la += (10 + p.lat * .3 - la) * f; path.push([lo, la]); } }
  const cam = t => { if (t < 2.8) { const f = S(1.3, 2.8, t); return {lon: 2 + 188 * f, lat: mix(17, 10, f), zoom: 1}; } const p = path[Math.min(path.length - 1, Math.round(t * 30))], z = S(8.0, 9.8, t) * (1 - S(13.5, 15.1, t)), e = S(19, 21, t); let lo = p[0] + turn(p[0], 2.35) * z, la = mix(p[1], 9.0, z); lo += turn(lo, 2) * e; la = mix(la, 17, e); return {lon: lo, lat: la, zoom: Math.exp(Math.log(13) * z)}; };
  const put = (s, y, font, size, col, al = 1, max = 980, x = 540, align = 'center') => { if (al <= 0) return; c.globalAlpha = al; c.textAlign = align; c.font = font.replace('$', size); const m = c.measureText(s).width; if (m > max) c.font = font.replace('$', Math.floor(size * max / m)); c.fillStyle = col; c.fillText(s, x, y); c.globalAlpha = 1; };
  const AN = '$px Anton', F5 = '500 $px "Fira Sans"', F4 = '400 $px "Fira Sans"', INK = '#faf0e0', GO = '#ffc868', SO = '#e2bfae';
  const flare = (x, y, r, a) => { const f = c.createRadialGradient(x, y, 0, x, y, r); [[0, '#fff'], [.08, '#fff4d0'], [.24, '#ffc86888'], [.5, '#ffb04a22'], [1, '#ffc86800']].forEach(q => f.addColorStop(...q)); c.globalAlpha = a; c.fillStyle = f; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1; };
  const cap = v => { const k = capShape(v, g); if (!k.show) return; const top = k.y - k.h, gd = c.createLinearGradient(k.x - k.rx, 0, k.x + k.rx, 0); [[0, '#6b5430'], [.22, '#ffc86b'], [.42, '#9e7b42'], [.66, '#ebb863'], [1, '#574424']].forEach(a => gd.addColorStop(...a)); c.globalAlpha = 1 - S(1.15, 1.6, v.zoom);
    c.strokeStyle = '#ffcc70'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(k.x, 0); c.lineTo(k.x, top - k.ring * 1.95); c.stroke(); c.lineWidth = 13 * k.k; c.beginPath(); c.arc(k.x, top - k.ring * .95, k.ring, 0, 7); c.stroke(); c.fillStyle = gd; c.beginPath(); c.moveTo(k.x - k.rx, top); c.lineTo(k.x - k.rx, k.y); c.ellipse(k.x, k.y, k.rx, k.ry, 0, Math.PI, 0, true); c.lineTo(k.x + k.rx, top); c.fill(); c.fillStyle = '#ffe099'; c.beginPath(); c.ellipse(k.x, top, k.rx, k.ry, 0, 0, 7); c.fill(); c.globalAlpha = 1; };
  return {D, og() { const q = document.createElement('canvas'), k = q.getContext('2d'), G2 = {x: 868, y: 342, R: 246, w: 1200, h: 630, dpr: 1}, v = {lon: 2, lat: 17, zoom: 1}; q.width = 1200; q.height = 630; render(v, G2, N); k.drawImage(canvas, 0, 0);
    const z = capShape(v, G2), top = z.y - z.h; k.strokeStyle = '#ffcc70'; k.lineWidth = 2; k.beginPath(); k.moveTo(z.x, 0); k.lineTo(z.x, top - z.ring * 1.95); k.stroke(); k.lineWidth = 2.4; k.beginPath(); k.arc(z.x, top - z.ring * .95, z.ring, 0, 7); k.stroke(); k.fillStyle = '#e0ae5c'; k.fillRect(z.x - z.rx, top, z.rx * 2, z.h + 2); k.fillStyle = '#ffe099'; k.beginPath(); k.ellipse(z.x, top, z.rx, z.ry, 0, 0, 7); k.fill();
    k.textBaseline = 'alphabetic'; k.fillStyle = '#faf0e0'; k.font = '88px Anton'; k.fillText('À QUELLE HEURE', 60, 246); k.fillText('PASSE-T-IL', 60, 350); k.fillStyle = '#ffc868'; k.fillText('CHEZ TOI ?', 60, 454); k.fillStyle = '#e2bfae'; k.font = '400 33px "Fira Sans"'; k.fillText('147\\u202f260 villes et villages,', 62, 516); k.fillText('un seul fil, une seule nuit.', 62, 558); return q.toDataURL('image/jpeg', .92); }, draw(t) {
    const v = cam(t), n0 = now(t); render(v, g, n0); c.drawImage(canvas, 0, 0); cap(v);
    if (t > 2.6 && n0 < N - 2) { const p = project(spot(n0), v, g); if (p[2] > 1 / DIST) flare(p[0], p[1], 120, 1); }
    const sh = c.createLinearGradient(0, 930, 0, 1060); sh.addColorStop(0, '#1f050d00'); sh.addColorStop(1, '#1f050d'); c.fillStyle = sh; c.globalAlpha = Math.max(.0, S(1.2, 3, v.zoom)); c.fillRect(0, 930, 1080, 420); c.globalAlpha = 1;
    /* the places he passes in Benin */
    const zb = S(9.0, 9.8, t) * (1 - S(13.6, 14.1, t));
    if (zb > 0) { c.globalAlpha = zb * .8; c.strokeStyle = '#fff'; c.lineWidth = 3; c.lineJoin = 'round'; c.beginPath(); BJ.forEach((q, k) => { const p = project(q, v, g); k ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); }); c.closePath(); c.stroke(); c.globalAlpha = 1; }
    stops.forEach((i, k) => { const on = S(i - 6, i + 1, n0) * zb; if (on > 0) { const p = project([...unit.subarray(i * 3, i * 3 + 3)], v, g); c.globalAlpha = on; c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.arc(p[0], p[1], 11, 0, 7); c.stroke(); c.shadowColor = '#1a040a'; c.shadowBlur = 12; for (let q = 0; q < 3; q++) put(names[i], p[1] + (k === 2 ? 50 : 11), F5, 38, '#fff', on, 500, p[0] + (k === 2 ? -10 : 28), k === 2 ? 'center' : 'left'); c.shadowBlur = 0; } });
    /* words */
    const a = 1 - S(2.5, 2.9, t); put('À QUELLE HEURE PASSE-T-IL', 1150, AN, 96, INK, a); put('CHEZ TOI ?', 1262, AN, 96, GO, a);
    const m = S(2.9, 3.2, t) * (1 - S(19.2, 19.7, t)); if (m > 0) { const i = Math.min(N - 1, Math.max(0, Math.floor(n0))), [h, mi] = hms(hourOf(i) + off[i]), be = zb;
      put(new Intl.NumberFormat('fr-FR').format(i + 1), 1160, AN, 122, GO, m); put('villes et villages', 1216, F4, 40, SO, m); put(be > .5 ? 'Minuit pile au Bénin' : names[i] + ', ' + nameIn(cc[i], 'fr') + ', ' + h + '\\u202fh\\u202f' + mi, 1288, F5, 46, INK, m); }
    const e = S(19.8, 20.3, t); put('TON VILLAGE N’EST PAS SUR SA LISTE ?', 1124, AN, 78, INK, e); put('VOILÀ POURQUOI IL N’EST JAMAIS PASSÉ.', 1218, AN, 78, GO, S(21.3, 21.7, t)); put('77 lieux au Bénin, 3\\u202f773 en Côte d’Ivoire', 1280, F5, 42, INK, S(22.6, 23, t)); put('Majoie Koutohounou. Données : GeoNames.', 1328, F4, 30, SO, e);
    return o.toDataURL('image/jpeg', .93); }};
})();
"""
hook = hook.replace('@BENIN', BENIN); i = src.rindex("document.documentElement.dataset.ready = '1';"); src = src[:i] + hook + src[i:]
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=PAGE, **k)
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path.startswith("/film.html"): b = src.encode(); s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
        else: super().do_GET()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"])
    g = b.new_context(viewport={"width": 400, "height": 300}, locale="fr-FR", reduced_motion="reduce").new_page(); g.on("pageerror", lambda e: print("ERR", e)); g.on("console", lambda m: print(m.text) if m.type == "error" and "404" not in m.text else None)
    g.goto(f"http://127.0.0.1:{srv.server_port}/film.html"); g.wait_for_function("window.FILM && document.documentElement.dataset.ready==='1'", timeout=60000)
    g.evaluate("Promise.all(['100px Anton','500 40px \"Fira Sans\"','400 40px \"Fira Sans\"'].map(f=>document.fonts.load(f,'ÀÉNŒh')))"); D = g.evaluate("FILM.D")
    shot = lambda t: base64.b64decode(g.evaluate(f"FILM.draw({t})").split(",")[1])
    if sys.argv[1] == "og": open(sys.argv[2], "wb").write(base64.b64decode(g.evaluate("FILM.og()").split(",")[1]))
    elif sys.argv[1] == "stills":
        for k, t in enumerate(map(float, sys.argv[2:])): s = time.time(); open(f"still-{k}.jpg", "wb").write(shot(t)); print(t, round(time.time() - s, 2), "s")
    else:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "tmp.mp4"], stdin=subprocess.PIPE)
        s = time.time()
        for k in range(int(D * FPS)):
            ff.stdin.write(shot(k / FPS))
            if k % 90 == 0: print(k, round(time.time() - s), "s", flush=True)
        ff.stdin.close(); assert ff.wait() == 0; os.replace("tmp.mp4", "tournee-du-pere-noel.mp4"); print("done", round(time.time() - s), "s")
    b.close()
