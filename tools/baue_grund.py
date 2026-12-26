#!/usr/bin/env python3
"""Ruhige Gründe: eine Fläche im Ton des Werks, etwas Licht aus der Mitte und ein feines Korn, sonst nichts.
Das Korn hat die Feinstruktur einer leeren Stelle des Bildes, aber zufällige Lage (gleiches Spektrum, zufällige Phase):
Motive, Flecken und Wiederholungen können so nicht entstehen."""
import os
import cv2, numpy as np
from PIL import Image
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder'); W, H = 1600, 1000; rng = np.random.default_rng(3)
def korn(datei, box):
    k = np.asarray(Image.open(os.path.join(Z, datei)).convert('RGB').crop(box).convert('L')).astype(np.float32); k -= cv2.GaussianBlur(k, (0, 0), 7)
    fenster = np.outer(np.hanning(k.shape[0]), np.hanning(k.shape[1])).astype(np.float32); sp = np.abs(np.fft.fft2(k * fenster, (H, W)))
    n = np.fft.ifft2(sp * np.exp(1j * np.angle(np.fft.fft2(rng.normal(size=(H, W)))))).real; return (n / n.std()).astype(np.float32)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); licht = np.exp(-(((x / W - .5) / .62) ** 2 + ((y / H - .42) / .72) ** 2))
for name, ton, tiefe, staerke, datei, box in (
    ('grund-grc-tag', (247, 241, 228), 11, 1.5, 'taucher.webp', (930, 70, 1250, 290)),
    ('grund-grc-nacht', (33, 24, 22), 8, 1.3, 'hirschjagd.webp', (840, 278, 978, 372)),
    ('grund-he-tag', (246, 240, 226), 11, 1.0, 'palme.webp', (267, 1347, 540, 1547)),
    ('grund-he-nacht', (37, 27, 24), 8, .8, 'palme.webp', (267, 1347, 540, 1547)),
    ('grund-ar-tag', (249, 240, 221), 14, 1.4, 'taucher.webp', (930, 70, 1250, 290)),
    ('grund-ar-nacht', (17, 20, 56), 10, 1.3, 'registan.webp', (150, 1040, 330, 1110))):
    g = np.float32(ton) - tiefe * (1 - licht[..., None]) * np.float32(ton) / max(ton) + korn(datei, box)[..., None] * staerke + rng.random((H, W, 1)) - .5
    p = os.path.join(Z, name + '.webp'); Image.fromarray(np.clip(g, 0, 255).round().astype(np.uint8)).save(p, quality=94, method=6); print(name, os.path.getsize(p))
