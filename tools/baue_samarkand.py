#!/usr/bin/env python3
"""Bilder für den arabischen Raum, beide aus der Tilla-Kori-Medrese in Samarkand.   Aufruf: baue_samarkand.py KUPPEL.jpg FASSADE.jpg
Tag: die Kuppel, kreisrund freigestellt und aufgehellt. Nacht: das Fliesenmosaik der Fassade, abgedunkelt.
Beide laufen am Rand über Transparenz aus. Nichts wird gemalt."""
import io, os, sys
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps
Image.MAX_IMAGE_PIXELS = None
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
def lade(p):
    im = ImageOps.exif_transpose(Image.open(p)); icc = im.info.get('icc_profile'); im = im.convert('RGB')
    if icc: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'))
    return im
def ab(rgb, a, name, q):
    p = os.path.join(Z, name); im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).round().astype(np.uint8), 'RGBA'); im.save(p, quality=q, method=6, alpha_quality=80); print(name, im.size, os.path.getsize(p))
s = lambda t: (lambda v: v * v * (3 - 2 * v))(np.clip(t, 0, 1))
labor = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2LAB); farbe = lambda x: cv2.cvtColor(x, cv2.COLOR_LAB2RGB)
# --- Kuppel: Mitte und Halbmesser des Kranzes in Koordinaten der Breite 2352, unten ist sie knapp angeschnitten
k = lade(sys.argv[1]); f = k.width / 2352; cx, cy, rx, ry = 1172, 809, 772, 764
B = 1440; k = np.asarray(k.crop([round(v * f) for v in (cx - rx, cy - ry, cx + rx, 1568)]).resize((B, round(B * (1568 - cy + ry) / (2 * rx))), Image.LANCZOS)).astype(np.float32) / 255
H = k.shape[0]; y, x = np.mgrid[0:H, 0:B].astype(np.float32); m = B / (2 * rx); d = np.hypot((x - B / 2) / (rx * m), (y - ry * m) / (ry * m))
lab = labor(np.power(k, .70)); lab[..., 0] = np.clip(lab[..., 0] * 1.08 + 2, 0, 98); lab[..., 1] *= .80; lab[..., 2] *= .92
a = s((1.0 - d) / .075) * s((H - 1 - y) / 26); ab(farbe(lab), a, 'kuppel.webp', 62)
# --- Fassade: ohne den weißen Streifen am rechten Rand
q = lade(sys.argv[2]); q = q.crop((0, 0, q.width - 26, q.height)); B = 1600
q = np.asarray(q.resize((B, round(q.height * B / q.width)), Image.LANCZOS)).astype(np.float32) / 255; H = q.shape[0]
lab = labor(q); L = lab[..., 0]; grund = s((38 - cv2.GaussianBlur(L, (0, 0), 1.5)) / 14)            # 1 auf dem blauen Grund, 0 auf dem Ornament
lab[..., 0] = np.minimum(L, 90) * (.80 - .10 * grund); lab[..., 1:] *= (.86 - .22 * grund)[..., None]
y, x = np.mgrid[0:H, 0:B].astype(np.float32); rand = np.minimum(np.minimum(x, B - 1 - x), np.minimum(y, H - 1 - y))
e = (np.abs((x - B * .508) / (B * .5)) ** 3 + np.abs((y - H * .522) / (H * .5)) ** 3) ** (1 / 3)                                          # Abstand vom Stern
aussen = s((1.02 - e) / .46) * s(rand / 90); zier = s((1.10 - e) / .34) * s(rand / 90)
ab(farbe(lab), aussen * grund + zier * (1 - grund), 'registan.webp', 60)
