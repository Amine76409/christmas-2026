"""Les formes que le sapin peut prendre. Chaque forme a autant de points que le sapin."""

import math

import numpy as np

from elements.message import points_du_texte
from objets import rng

CENTRE = np.array([0, 0.95, 0])


def coeur(n):
    a, r = rng.uniform(0, 2 * math.pi, n), np.sqrt(rng.random(n))
    x = 16 * np.sin(a) ** 3
    y = 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)
    # Plus on est près du bord, plus c'est fin
    z = np.sqrt(1 - r ** 2) * 0.32 * rng.choice((-1, 1), n)
    return np.stack([x * r / 17 * 0.85, y * r / 17 * 0.85, z], 1), (255, 45, 80)


def flocon(n):
    branche = rng.integers(0, 6, n) * math.pi / 3
    r = rng.uniform(0, 0.95, n)
    x, y = r.copy(), np.zeros(n)
    cote = rng.random(n) < 0.55                      # les petites branches
    noeud = rng.choice((0.35, 0.58, 0.78), n)
    long = rng.random(n) * (1.05 - noeud) * 0.5
    sens = rng.choice((-1, 1), n) * math.pi / 3
    x[cote] = (noeud + long * np.cos(sens))[cote]
    y[cote] = (long * np.sin(sens))[cote]
    x, y = x + rng.normal(0, 0.012, n), y + rng.normal(0, 0.012, n)
    c, s = np.cos(branche), np.sin(branche)
    return np.stack([x * c - y * s, x * s + y * c, rng.uniform(-0.04, 0.04, n)], 1), (170, 220, 255)


def annee(n):
    x, y, larg, haut = points_du_texte("2026", 40)
    i = rng.integers(0, len(x), n)
    unite = 1.9 / larg
    px = (x[i] + rng.random(n) - larg / 2) * unite
    py = -(y[i] + rng.random(n) - haut / 2) * unite * 1.25
    return np.stack([px, py, rng.uniform(-0.12, 0.12, n)], 1), (255, 205, 70)


def galaxie(n):
    r = rng.random(n) ** 0.7 * 1.15
    a = r * 5 + rng.integers(0, 3, n) * 2 * math.pi / 3 + rng.normal(0, 0.18, n)
    return np.stack([r * np.cos(a), rng.normal(0, 0.05, n) * (1.3 - r), r * np.sin(a)], 1), (190, 130, 255)


FORMES = [("Sapin", None), ("Cœur", coeur), ("Flocon", flocon), ("2026", annee), ("Galaxie", galaxie)]
