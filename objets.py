"""Construction des objets : chaque objet est un nuage de points 3D."""

import math

import numpy as np

rng = np.random.default_rng(2026)


# Chaque objet = une liste de points 3D (x, y, z) + une couleur par point.
# y est la hauteur (0 = le sol).

def tree_radius(y):
    """Rayon du sapin à la hauteur y (avec des 'étages' de branches)."""
    h = (y - 0.15) / 1.55                       # 0 en bas, 1 en haut
    tiers = (h * 6) % 1                         # 6 étages
    return 0.85 * (1 - h) * (0.75 + 0.25 * tiers)


def build_tree(n=13000):
    y = rng.uniform(0.15, 1.70, n)
    a = rng.uniform(0, 2 * math.pi, n)
    r = tree_radius(y) * np.sqrt(rng.uniform(0.6, 1.0, n))   # surtout en surface
    pts = np.stack([r * np.cos(a), y, r * np.sin(a)], axis=1)
    green = rng.uniform(0.6, 1.0, n)[:, None]
    col = np.array([40, 190, 70]) * green + np.array([10, 10, 10])
    # Le tronc
    m = 600
    ty = rng.uniform(0.0, 0.2, m)
    ta = rng.uniform(0, 2 * math.pi, m)
    trunk = np.stack([0.08 * np.cos(ta), ty, 0.08 * np.sin(ta)], axis=1)
    tcol = np.tile([110, 70, 40], (m, 1))
    pts, col = np.vstack([pts, trunk]), np.vstack([col, tcol])
    # Vers où regarde chaque point : vers l'extérieur, et un peu vers le haut
    n = pts * [1, 0, 1]
    n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6)
    n[:, 1] = 0.35
    return pts.astype(np.float32), col.astype(np.float32), n.astype(np.float32)


def build_ground(n=12000):
    a = rng.uniform(0, 2 * math.pi, n)
    r = 2.0 * np.sqrt(rng.uniform(0, 1, n))
    pts = np.stack([r * np.cos(a), np.zeros(n), r * np.sin(a)], axis=1)
    col = np.tile([185, 205, 240], (n, 1)) * rng.uniform(0.7, 1.0, n)[:, None]
    return pts, col


def build_star(n=500):
    """Étoile à 5 branches (toujours face à nous)."""
    a = rng.uniform(0, 2 * math.pi, n)
    branch = np.abs(np.cos(a * 5 / 2))            # 1 sur les pointes
    r = rng.uniform(0, 1, n) * (0.06 + 0.10 * branch ** 3)
    pts = np.stack([r * np.sin(a), 1.80 + r * np.cos(a), np.zeros(n)], axis=1)
    col = np.tile([255, 210, 60], (n, 1))
    return pts, col


def build_garland(n=2500):
    """Une spirale rouge qui descend autour du sapin."""
    s = np.linspace(0, 1, n)                      # 0 = en haut, 1 = en bas
    y = 1.60 - s * 1.35
    a = s * 5 * 2 * math.pi
    r = tree_radius(y) + 0.03
    pts = np.stack([r * np.cos(a), y, r * np.sin(a)], axis=1)
    return pts, s


def build_gifts():
    """Des cadeaux (cubes) autour du pied du sapin : (centre, taille, points, couleurs, normales)."""
    colors = [(200, 30, 40), (40, 80, 200), (120, 50, 180), (30, 140, 90), (210, 160, 40)]
    cadeaux = []
    for i, color in enumerate(colors):
        a = i * 2 * math.pi / len(colors) + 0.4
        size = rng.uniform(0.12, 0.18)
        centre = np.array([0.95 * math.cos(a), size, 0.95 * math.sin(a)])
        p = rng.uniform(-1, 1, (900, 3))
        face = rng.integers(0, 3, 900)            # on met chaque point sur une face
        lignes = np.arange(900)
        p[lignes, face] = np.sign(p[lignes, face])
        normales = np.zeros((900, 3))
        normales[lignes, face] = p[lignes, face]
        ribbon = (np.abs(p[:, 0]) < 0.15) | (np.abs(p[:, 2]) < 0.15)
        c = np.where(ribbon[:, None], np.array([240, 220, 120]), np.array(color))
        cadeaux.append((centre, size, p * size + centre, c, normales))
    return cadeaux


def build_balls(count=45, per_ball=60):
    """Des boules de couleur sur les branches. Renvoie aussi le numéro de chaque boule."""
    colors = [(230, 40, 50), (50, 110, 230), (240, 190, 50), (230, 100, 180), (200, 200, 210)]
    pts, col, nor, ids = [], [], [], []
    for i in range(count):
        y = rng.uniform(0.25, 1.55)
        a = rng.uniform(0, 2 * math.pi)
        r = tree_radius(y) + 0.02
        center = np.array([r * math.cos(a), y, r * math.sin(a)])
        d = rng.normal(size=(per_ball, 3))
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
        pts.append(center + d * 0.055)
        nor.append(d)
        col.append(np.tile(colors[i % len(colors)], (per_ball, 1)))
        ids.append(np.full(per_ball, i))
    return np.vstack(pts), np.vstack(col), np.vstack(nor), np.concatenate(ids)


def build_boite(larg, haut, long, n):
    """Une boîte : (points, normales). Sert pour le train."""
    p = rng.uniform(-1, 1, (n, 3))
    lignes, face = np.arange(n), rng.integers(0, 3, n)
    p[lignes, face] = np.sign(p[lignes, face])
    normales = np.zeros((n, 3))
    normales[lignes, face] = p[lignes, face]
    return p * [larg / 2, haut / 2, long / 2], normales
