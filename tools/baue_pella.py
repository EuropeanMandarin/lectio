#!/usr/bin/env python3
"""Griechische Nacht: Hirschjagd-Mosaik aus Pella.   Aufruf: baue_pella.py PELLA.jpg
Das schräg fotografierte Mosaik wird entzerrt (Mittelbild nach den veröffentlichten Maßen 3,24 x 3,17 m), der Farbstich des
Saallichts ausgeglichen; am Rand läuft es über Transparenz aus. Nichts wird gemalt.
Die Gründe: baue_grund.py."""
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
