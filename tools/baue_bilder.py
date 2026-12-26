#!/usr/bin/env python3
"""Schneidet die Bilder der App aus den Museumsdateien zu. Aufruf: baue_bilder.py LANDSCHAFT SZENE STICH MEDUSA LOEWE ESEL
Es wird nur beschnitten und verkleinert, nie retuschiert."""
import io, os, sys
from PIL import Image, ImageCms, ImageOps
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
def lade(p):
    im = ImageOps.exif_transpose(Image.open(p)); icc = im.info.get('icc_profile'); im = im.convert('RGB')
    return ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB')) if icc else im
def schnitt(im, b, breite, name, q=80):
    w, h = im.size; r = im.crop((int(b[0]*w), int(b[1]*h), int(b[2]*w), int(b[3]*h)))
    if r.width > breite: r = r.resize((breite, round(r.height*breite/r.width)), Image.LANCZOS)
    r.save(os.path.join(Z, name), quality=q, method=6); print(name, r.size, os.path.getsize(os.path.join(Z, name)))
l, s, d, m, w, e = map(lade, sys.argv[1:7])
schnitt(l, (.165, .185, .84, .765), 1800, 'landschaft.webp', 74)
schnitt(s, (.084, .135, .905, .985), 1700, 'aegyptisch.webp', 74)
schnitt(s, (.68, .175, .90, .60), 834, 'grund.webp', 62)
schnitt(d, (.030, .022, .978, .957), 560, 'daphne.webp', 78)
schnitt(d, (.030, .022, .978, .957), 1500, 'daphne-gross.webp', 72)
schnitt(m, (.0715, .0625, .925, .932), 1400, 'medusa.webp', 74)
schnitt(w, (.112, .104, .872, .652), 1400, 'loewe.webp', 80)
schnitt(e, (.098, .080, .928, .895), 1400, 'esel.webp', 76)
