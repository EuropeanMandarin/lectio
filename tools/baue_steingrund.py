#!/usr/bin/env python3
"""Setzt aus den bildfreien Stellen des Esel-Mosaiks (Getty 75.AH.119) eine größere Fläche zusammen.
Es werden nur Originalausschnitte aneinandergelegt (Nähte entlang der kleinsten Abweichung), nichts wird gemalt.
Aufruf: baue_steingrund.py ESEL.jpg"""
import os, sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
FELDER = [(395, 640, 590, 905), (640, 250, 815, 440), (780, 725, 945, 1000), (400, 200, 585, 270), (655, 170, 790, 250), (420, 420, 590, 540), (1010, 700, 1055, 900), (1115, 800, 1140, 990)]
P, U = 78, 22; W, H = 1456 + U, 952 + U; rng = np.random.default_rng(4)
K = []
for x0, y0, x1, y1 in FELDER:
    for y in range(y0, y1 - P + 1, 7):
        for x in range(x0, x1 - P + 1, 7): K.append(im[y:y+P, x:x+P])
K = np.stack(K); mw = K.mean((1, 2)); K = K[np.abs(mw - np.median(mw, 0)).max(1) < 16]
rot = ((K[..., 0] - K[..., 2] > 62) & (K[..., 0] < 165)).mean((1, 2)); grau = (K.max(3) < 105).mean((1, 2)); K = K[(rot < np.quantile(rot, .7)) & (grau < np.quantile(grau, .8))]
K = K - (K.mean((1, 2), keepdims=True) - np.median(mw, 0)) * .8        # Helligkeit angleichen
print(len(K), 'Stücke')
def naht(e):                                                       # senkrechter Schnitt kleinster Kosten
    c = e.copy()
    for i in range(1, len(c)):
        p = np.pad(c[i-1], 1, constant_values=1e9); c[i] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    m = np.zeros(e.shape, bool); j = int(c[-1].argmin())
    for i in range(len(c) - 1, -1, -1):
        m[i, :j+1] = True
        if i: lo = max(0, j - 1); j = lo + int(c[i-1, lo:j+2].argmin())
    return m
o = np.zeros((H, W, 3), np.float32); S = P - U; zuletzt = []
for y in range(0, H - P + 1, S):
    for x in range(0, W - P + 1, S):
        a = o[y:y+P, x:x+P]; f = np.zeros(len(K), np.float32)
        if x: f += ((K[:, :, :U] - a[:, :U]) ** 2).mean((1, 2, 3))
        if y: f += ((K[:, :U] - a[:U]) ** 2).mean((1, 2, 3))
        for z in zuletzt[-40:]: f[z] += 1e6
        k = int(rng.choice(np.argsort(f)[:6])) if x or y else int(rng.integers(len(K))); zuletzt.append(k); n = K[k].copy(); alt = np.zeros((P, P), bool)
        if x: alt[:, :U] |= naht(((n[:, :U] - a[:, :U]) ** 2).sum(2))
        if y: alt[:U] |= naht(((n[:U] - a[:U]) ** 2).sum(2).T).T
        n[alt] = a[alt]; o[y:y+P, x:x+P] = n
o = o[:H - U - 20, :W - U - 20]
r = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder', 'grund-stein.webp')
r.save(Z, quality=55, method=6); print(r.size, os.path.getsize(Z))
