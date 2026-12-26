#!/usr/bin/env python3
"""Bilder und Grund für den hebräischen Raum: Mosaiken der Synagoge von Naro (Hammam Lif), Brooklyn Museum.
Aufruf: baue_naro.py PALME.jpg MENORA.jpg
Die Palme wird perspektivisch entzerrt, beide werden beschnitten und verkleinert, nichts wird gemalt.
Die Gründe: baue_grund.py."""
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
