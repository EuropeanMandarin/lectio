#!/usr/bin/env python3
"""Bilder und Grund für den griechischen Raum: Taucher von Paestum, Frühlingsfresko von Akrotiri.
Aufruf: baue_griechenland.py TAUCHER.jpg FRUEHLING.jpg
Beide werden beschnitten und verkleinert; beim Taucher werden zusätzlich Licht, Kontrast und Farbe angepasst. Nichts wird gemalt.
Der Grund besteht aus bildfreien Putzstellen beider Wände (überlappende Stücke, weich verblendet, verstärkter Kontrast); nachts dunkel."""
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
# --- Grund: bildfreie Putzstellen beider Wände (Koordinaten der Breiten 2576 und 2352), Taucherplatte überwiegt
def putz(im, breite, f, felder):
    r = np.asarray(im.resize((round(breite * f), round(im.height * breite * f / im.width)), Image.LANCZOS)).astype(np.float32)
    r = r.mean(2, keepdims=True) * .55 + r * .45                    # Farbflecken dämpfen
    return [(lambda c: c - cv2.GaussianBlur(c, (0, 0), 90))(r[round(y0*f):round(y1*f), round(x0*f):round(x1*f)]) for x0, y0, x1, y1 in felder]
TA = putz(t, 2576, 1.35, [(470, 180, 890, 560), (255, 400, 730, 850), (930, 180, 1400, 560), (1300, 175, 2030, 480), (1190, 470, 1540, 845)])
AK = putz(a, 2352, 1.7, [(340, 170, 620, 300), (780, 160, 1030, 400), (1800, 640, 1970, 850)])
W, H, P, S = 1600, 1066, 400, 210; rng = np.random.default_rng(11)
o = np.zeros((H + 2*P, W + 2*P, 3), np.float32); q = np.zeros(o.shape[:2], np.float32)
for y in range(0, H + P, S):
    for x in range(0, W + P, S):
        Q = AK if rng.random() < .22 else TA; c = Q[rng.integers(len(Q))]; h, b = min(P, c.shape[0]), min(P, c.shape[1])
        i, j = rng.integers(c.shape[0] - h + 1), rng.integers(c.shape[1] - b + 1); s = c[i:i+h, j:j+b][:, ::rng.choice([-1, 1])]
        r = lambda n: (lambda v: v * v * (3 - 2 * v))(np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 80, 0, 1))
        m = np.outer(r(h), r(b)).astype(np.float32) + 1e-4; o[y:y+h, x:x+b] += s * m[..., None]; q[y:y+h, x:x+b] += m * m
o = o[P//2:P//2+H, P//2:P//2+W] / np.sqrt(q[P//2:P//2+H, P//2:P//2+W])[..., None]
o += cv2.resize(rng.normal(size=(7, 10)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * 6
ab(Image.fromarray(np.clip(np.float32([231, 219, 196]) + o * 1.25, 0, 255).astype(np.uint8)), 'grund-putz.webp', 60)
ab(Image.fromarray(np.clip(np.float32([50, 38, 34]) + o * .5, 0, 255).astype(np.uint8)), 'grund-putz-nacht.webp', 62)
