#!/usr/bin/env python3
"""Bilder und Grund für den griechischen Raum: Taucher von Paestum, Frühlingsfresko von Akrotiri.
Aufruf: baue_griechenland.py TAUCHER.jpg FRUEHLING.jpg
Beide werden nur beschnitten und verkleinert. Der Grund besteht aus bildfreien Stellen der Taucherplatte
(überlappende Stücke, weich verblendet, Helligkeitsverlauf der Aufnahme ausgeglichen); nachts derselbe Grund, abgedunkelt."""
import io, os, sys
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps
Image.MAX_IMAGE_PIXELS = None
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
def lade(p):
    im = ImageOps.exif_transpose(Image.open(p)); icc = im.info.get('icc_profile'); im = im.convert('RGB')
    return ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB')) if icc else im
def ab(im, name, q):
    p = os.path.join(Z, name); im.save(p, quality=q, method=6); print(name, im.size, os.path.getsize(p))
def schnitt(im, breite, box, b):
    f = im.width / breite; c = im.crop([round(v * f) for v in box]); return c.resize((b, round(c.height * b / c.width)), Image.LANCZOS)
t, a = map(lade, sys.argv[1:3])
ab(schnitt(t, 2576, (158, 113, 2498, 1352), 1900), 'taucher.webp', 74)
ab(schnitt(a, 2352, (334, 156, 2352, 1568), 1800), 'fruehling.webp', 70)
# --- Grund: Felder in Koordinaten der Breite 2576
im = np.asarray(t.resize((2576, round(t.height * 2576 / t.width)), Image.LANCZOS))
FELDER = [(470, 190, 880, 540), (1200, 170, 2050, 470), (260, 400, 720, 830), (1230, 480, 1530, 700)]
W, H, P, S = 1500, 1000, 230, 150; rng = np.random.default_rng(5)
fein = im.astype(np.float32) - cv2.GaussianBlur(im, (0, 0), 60).astype(np.float32)
ton = np.median(im[480:700, 1230:1530].reshape(-1, 3), 0)               # Farbton des warmen Putzes neben dem Taucher
o = np.zeros((H + 2*P, W + 2*P, 3), np.float32); g = np.zeros(o.shape[:2], np.float32); q = np.zeros_like(g)
r = np.clip(np.minimum(np.arange(P), np.arange(P)[::-1]) / 45, 0, 1); r = r * r * (3 - 2 * r); m = np.outer(r, r).astype(np.float32) + 1e-4
for y in range(0, H + P, S):
    for x in range(0, W + P, S):
        x0, y0, x1, y1 = FELDER[rng.choice(4, p=[.24, .44, .24, .08])]; i, j = rng.integers(y0, max(y0 + 1, y1 - P)), rng.integers(x0, max(x0 + 1, x1 - P))
        s = fein[i:i+P, j:j+P][:, ::rng.choice([-1, 1])]
        o[y:y+P, x:x+P] += s * m[..., None]; g[y:y+P, x:x+P] += m; q[y:y+P, x:x+P] += m * m
o = o[P//2:P//2+H, P//2:P//2+W] / np.sqrt(q[P//2:P//2+H, P//2:P//2+W])[..., None]
wolke = cv2.resize(rng.normal(size=(6, 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * 5
o = o * 1.35 + wolke
ab(Image.fromarray(np.clip(ton + o, 0, 255).astype(np.uint8)), 'grund-putz.webp', 55)
ab(Image.fromarray(np.clip((ton + o * 1.6) * np.float32([.29, .26, .25]), 0, 255).astype(np.uint8)), 'grund-putz-nacht.webp', 62)
