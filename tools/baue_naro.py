#!/usr/bin/env python3
"""Bilder und Grund für den hebräischen Raum: Mosaiken der Synagoge von Naro (Hammam Lif), Brooklyn Museum.
Aufruf: baue_naro.py PALME.jpg MENORA.jpg
Die Palme wird perspektivisch entzerrt, beide werden beschnitten und verkleinert, nichts wird gemalt.
Der Grund besteht aus bildfreien Stellen der Palme (Nähte entlang der kleinsten Abweichung);
grund-naro-nacht.webp ist derselbe Grund, abgedunkelt und etwas wärmer."""
import io, os, sys
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
def lade(p):
    im = ImageOps.exif_transpose(Image.open(p)); icc = im.info.get('icc_profile'); im = im.convert('RGB')
    return ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB')) if icc else im
def ab(im, name, q):
    p = os.path.join(Z, name); im.save(p, quality=q, method=6); print(name, im.size, os.path.getsize(p))
p, m = map(lade, sys.argv[1:3])
f = p.width / 1568                                                  # Ecken des Bildfelds innerhalb der dunklen Randlinie
ecken = np.float32([(262, 84), (1188, 84), (1181, 2136), (303, 2150)]) * f
B, H = 1200, 2660
q = cv2.warpPerspective(np.asarray(p), cv2.getPerspectiveTransform(ecken, np.float32([(0, 0), (B, 0), (B, H), (0, H)])), (B, H), flags=cv2.INTER_AREA)
ab(Image.fromarray(q), 'palme.webp', 72)
ab(m.crop((58, 60, 1478, 940)), 'menora.webp', 78)
im = cv2.resize(q, (900, 1995), interpolation=cv2.INTER_AREA).astype(np.float32)
# --- Grund
FELDER = [(12, 640, 200, 1190), (200, 1010, 405, 1160), (600, 1000, 890, 1200), (600, 820, 690, 1000)]
P, U = 78, 22; W, Hg = 1456 + U, 952 + U; rng = np.random.default_rng(7)
K = np.stack([im[y:y+P, x:x+P] for x0, y0, x1, y1 in FELDER for y in range(y0, y1 - P + 1, 7) for x in range(x0, x1 - P + 1, 7)])
if '--felder' in sys.argv:
    v = im.astype(np.uint8).copy()
    for a in FELDER: cv2.rectangle(v, a[:2], a[2:], (255, 0, 0), 3)
    Image.fromarray(v).save('/tmp/felder.png')
mw = K.mean((1, 2)); ziel = np.median(mw, 0); K = K[np.abs(mw - ziel).max(1) < 22]; dunkel = (K.max(3) < 110).mean((1, 2)); K = K[dunkel < .01]
K = K - (K.mean((1, 2), keepdims=True) - ziel) * .85
print(len(K), 'Stücke')
def naht(e):
    c = e.copy()
    for i in range(1, len(c)):
        r = np.pad(c[i-1], 1, constant_values=1e9); c[i] += np.minimum(np.minimum(r[:-2], r[1:-1]), r[2:])
    s = np.zeros(e.shape, bool); j = int(c[-1].argmin())
    for i in range(len(c) - 1, -1, -1):
        s[i, :j+1] = True
        if i: lo = max(0, j - 1); j = lo + int(c[i-1, lo:j+2].argmin())
    return s
o = np.zeros((Hg, W, 3), np.float32); S = P - U; zuletzt = []
for y in range(0, Hg - P + 1, S):
    for x in range(0, W - P + 1, S):
        a = o[y:y+P, x:x+P]; e = np.zeros(len(K), np.float32)
        if x: e += ((K[:, :, :U] - a[:, :U]) ** 2).mean((1, 2, 3))
        if y: e += ((K[:, :U] - a[:U]) ** 2).mean((1, 2, 3))
        for z in zuletzt[-40:]: e[z] += 1e6
        k = int(rng.choice(np.argsort(e)[:5])) if x or y else 0; zuletzt.append(k); n = K[k].copy(); alt = np.zeros((P, P), bool)
        if x: alt[:, :U] |= naht(((n[:, :U] - a[:, :U]) ** 2).sum(2))
        if y: alt[:U] |= naht(((n[:U] - a[:U]) ** 2).sum(2).T).T
        n[alt] = a[alt]; o[y:y+P, x:x+P] = n
o = np.clip(o[:Hg - U - 20, :W - U - 20], 0, 255)
ab(Image.fromarray(o.astype(np.uint8)), 'grund-naro.webp', 52)
ab(Image.fromarray((o * np.float32([.30, .275, .27])).astype(np.uint8)), 'grund-naro-nacht.webp', 60)
