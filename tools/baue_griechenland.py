#!/usr/bin/env python3
"""Bilder und Grund für den griechischen Raum: Taucher von Paestum, Frühlingsfresko von Akrotiri.
Aufruf: baue_griechenland.py TAUCHER.jpg FRUEHLING.jpg
Beide werden beschnitten und verkleinert; beim Taucher werden zusätzlich Licht, Kontrast und Farbe angepasst. Nichts wird gemalt.
Die Nacht: baue_pella.py, die Gründe: baue_grund.py."""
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
def licht(im):
    """Gleicht das ungleiche, links kühle Museumslicht aus und kräftigt Kontrast und Farbe gleichmäßig über das ganze Bild."""
    x = np.asarray(im).astype(np.float32); lab = cv2.cvtColor(x / 255, cv2.COLOR_RGB2LAB); putz = ((lab[..., 0] > 55) & (np.hypot(lab[..., 1], lab[..., 2]) < 24)).astype(np.float32)
    k = 1 / 8; kl = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), (0, 0), 28)
    feld = kl(x * putz[..., None]) / (kl(putz)[..., None] + 1e-3); feld = cv2.resize(feld, im.size, interpolation=cv2.INTER_CUBIC)
    x = np.clip(x * (np.float32([226, 210, 180]) / feld) ** .8, 0, 255)
    lab = cv2.cvtColor(x / 255, cv2.COLOR_RGB2LAB); L = lab[..., 0]
    lab[..., 0] = np.clip(L + 1.25 * (L - cv2.GaussianBlur(L, (0, 0), 1.6)) * .5 + (L - 78) * .16, 0, 100)
    m = np.median(lab[..., 1:].reshape(-1, 2), 0); lab[..., 1:] = m + (lab[..., 1:] - m) * 1.45
    return Image.fromarray((np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1) * 255).astype(np.uint8))
ab(licht(schnitt(t, 2576, (158, 113, 2498, 1352), 1900)), 'taucher.webp', 76)
ab(schnitt(a, 2352, (334, 156, 2352, 1568), 1800), 'fruehling.webp', 70)
