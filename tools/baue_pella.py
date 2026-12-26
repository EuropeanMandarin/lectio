#!/usr/bin/env python3
"""Griechische Nacht: Hirschjagd-Mosaik aus Pella.   Aufruf: baue_pella.py PELLA.jpg
Das schräg fotografierte Mosaik wird entzerrt (Mittelbild nach den veröffentlichten Maßen 3,24 x 3,17 m), der Farbstich des
Saallichts ausgeglichen; am Rand läuft es über Transparenz aus. Der Grund ist aus leeren dunklen Stellen des Mittelbilds
zusammengesetzt (Nähte entlang der kleinsten Abweichung). Nichts wird gemalt."""
import io, os, sys
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps
Image.MAX_IMAGE_PIXELS = None
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
def ab(im, name, q, **k):
    p = os.path.join(Z, name); im.save(p, quality=q, method=6, **k); print(name, im.size, os.path.getsize(p))
i = ImageOps.exif_transpose(Image.open(sys.argv[1])); icc = i.info.get('icc_profile'); i = i.convert('RGB')
if icc: i = ImageCms.profileToProfile(i, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'))
im = np.asarray(i); h, w = im.shape[:2]
ecken = np.float32([(612, 190), (1730, 197), (1862, 1278), (470, 1275)]) * (w / 2322)     # Außenkante des Mittelbilds
B, H = 1296, 1268; ox, oy, W, Hg = 560, 420, 2416, 2200
M = cv2.getPerspectiveTransform(ecken, np.float32([(ox, oy), (ox + B, oy), (ox + B, oy + H), (ox, oy + H)]))
r = cv2.warpPerspective(cv2.GaussianBlur(im, (0, 0), 1.2), M, (W, Hg), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
da = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W, Hg)); da[:, :126] = 0; da[:, 2272:] = 0   # ohne den äußeren Wellenrand
# --- Farbstich: Ton der dunklen Kiesel örtlich messen und auf ein warmes Dunkel ziehen
lab = cv2.cvtColor(r.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L = lab[..., 0]
g = lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), 22), (W, Hg), interpolation=cv2.INTER_CUBIC)
d = ((cv2.GaussianBlur(L, (0, 0), 5) < 27) & (da > 0)).astype(np.float32); n = g(d) + 1e-3
for k, ziel in ((1, 4.5), (2, 4.0)): lab[..., k] += (ziel - g(lab[..., k] * d) / n) * .85
lab[..., 0] += (17 - g(L * d) / n) * .8; L = lab[..., 0]
lab[..., 0] = np.clip(L + (L - 30) * np.where(L > 30, .30, .12) + 1, 0, 97); lab[..., 1:] *= 1.12
v = np.clip((lab[..., 0] - 30) / 35, 0, 1); lab[..., 1] += 3.2 * v; lab[..., 2] += 4.5 * v          # helle Steine: Rest des Grünstichs
r = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1).astype(np.float32)
# --- Bild: läuft außen aus, helle Ranken etwas später als der dunkle Grund
x0, y0, x1, y1 = 126, 140, 2272, 1972
dist = cv2.distanceTransform(cv2.copyMakeBorder(da[y0:y1, x0:x1], 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]
hell = np.clip((cv2.cvtColor(r[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY) - .2) * 2.2, 0, 1)
s = lambda t: (lambda v: v * v * (3 - 2 * v))(np.clip(t, 0, 1)); a = np.maximum(s((dist - 6) / 330), s((dist - 6) / 210) * hell)
rgba = np.dstack([r[y0:y1, x0:x1], a]); b = 1600; rgba = cv2.resize(rgba, (b, round(b * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA)
ab(Image.fromarray((rgba * 255).round().astype(np.uint8), 'RGBA'), 'hirschjagd.webp', 58, alpha_quality=70)
# --- Grund
q = .8; k = cv2.resize(r, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) * 255
F = [(1050, 512, 1190, 580), (1250, 510, 1440, 640), (1140, 1000, 1300, 1150), (590, 480, 830, 610), (1750, 1310, 1850, 1450), (590, 950, 680, 1150), (690, 1270, 790, 1370), (1560, 1230, 1690, 1330)]
P, U = 62, 24; S = P - U; GW, GH = S * 40 + U, S * 27 + U; rng = np.random.default_rng(4)
if '--felder' in sys.argv:
    v = (r * 255).astype(np.uint8).copy(); [cv2.rectangle(v, f[:2], f[2:], (255, 255, 0), 3) for f in F]; Image.fromarray(v[400:1720, 540:1880]).save('/tmp/felder.png')
K = np.stack([k[y:y+P, x:x+P] for X0, Y0, X1, Y1 in F for y in range(round(Y0*q), round(Y1*q) - P + 1, 3) for x in range(round(X0*q), round(X1*q) - P + 1, 2)])
m = K.mean((1, 2)); z = np.median(m, 0); fleck = cv2.GaussianBlur(k, (0, 0), 2.2).max(2); spitze = np.array([fleck[y:y+P, x:x+P].max() for X0, Y0, X1, Y1 in F for y in range(round(Y0*q), round(Y1*q) - P + 1, 3) for x in range(round(X0*q), round(X1*q) - P + 1, 2)])
K = K[(np.abs(m - z).max(1) < 22) & (spitze < np.percentile(spitze, 55))]; n0 = len(K); K = K - (K.mean((1, 2), keepdims=True) - z) * .92; K = np.concatenate([K, K[:, :, ::-1], K[:, ::-1], K[:, ::-1, ::-1]]); print(len(K), 'Stücke, Ton', z)
def naht(e):
    c = e.copy()
    for t in range(1, len(c)): p = np.pad(c[t-1], 1, constant_values=1e9); c[t] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    o = np.zeros(e.shape, bool); j = int(c[-1].argmin())
    for t in range(len(c) - 1, -1, -1):
        o[t, :j+1] = True
        if t: lo = max(0, j - 1); j = lo + int(c[t-1, lo:j+2].argmin())
    return o
o = np.zeros((GH, GW, 3), np.float32); zul = []
for y in range(0, GH - P + 1, S):
    for x in range(0, GW - P + 1, S):
        A = o[y:y+P, x:x+P]; e = np.zeros(len(K), np.float32)
        if x: e += ((K[:, :, :U] - A[:, :U]) ** 2).mean((1, 2, 3))
        if y: e += ((K[:, :U] - A[:U]) ** 2).mean((1, 2, 3))
        for t in zul[-90:]:
            for v in range(4): e[max(0, v*n0 + t - 12):v*n0 + t + 13] += 1e6
        j = int(rng.choice(np.argsort(e)[:12])) if x or y else 0; zul.append(j % n0); N = K[j].copy(); alt = np.zeros((P, P), bool)
        if x: alt[:, :U] |= naht(((N[:, :U] - A[:, :U]) ** 2).sum(2))
        if y: alt[:U] |= naht(((N[:U] - A[:U]) ** 2).sum(2).T).T
        N[alt] = A[alt]; o[y:y+P, x:x+P] = N
wolke = cv2.resize(rng.normal(size=(6, 9)).astype(np.float32), (GW, GH), interpolation=cv2.INTER_CUBIC)[..., None] * 2
o -= z; hl = o.mean(2, keepdims=True); o = (o - hl) * .6 + np.where(hl > 14, 14 + (hl - 14) * .25, hl)          # einzelne Glanzpunkte dämpfen
ab(Image.fromarray(np.clip(cv2.GaussianBlur(o, (0, 0), .7) * .36 + np.float32([38, 27, 25]) + wolke, 0, 255).astype(np.uint8)), 'grund-kiesel.webp', 55)
