"""Tout ce qu'on accroche au sapin, et ce qu'on pose dessous."""

import math

import numpy as np

from objets import build_balls, build_garland, build_gifts, build_star
from reglages import T_BALLS, T_GARLAND, T_GIFTS, T_STAR


class Guirlande:
    def __init__(self, monde):
        self.pts, self.place = build_garland()
        self.nor = self.pts * [1, 0, 1]
        self.nor /= np.linalg.norm(self.nor, axis=1, keepdims=True)

    def dessiner(self, scene, monde):
        ok = self.place < (monde.t - T_GARLAND) / 2.0       # elle se déroule du haut vers le bas
        scene.points(self.pts[ok], (220, 30, 40), scene.eclairer(self.nor[ok]))


class Cadeaux:
    def __init__(self, monde):
        self.liste = build_gifts()

    def dessiner(self, scene, monde):
        for i, (centre, taille, pts, col, nor) in enumerate(self.liste):
            # Ils tombent du ciel l'un après l'autre
            age = monde.t - T_GIFTS - i * 0.25
            if age > 0:
                chute = max(0.0, 1 - age * 2.2) ** 2 * 2.5
                scene.points(pts + [0, chute, 0], col, scene.eclairer(nor))


class Boules:
    def __init__(self, monde):
        self.pts, self.col, self.nor, self.numero = build_balls()

    def dessiner(self, scene, monde):
        ok = self.numero < (monde.t - T_BALLS) * 12         # 12 boules par seconde
        scene.points(self.pts[ok], self.col[ok], scene.eclairer(self.nor[ok]) * 1.1)


class Etoile:
    def __init__(self, monde):
        self.pts, self.col = build_star()

    def dessiner(self, scene, monde):
        if monde.t > T_STAR:
            eclat = 0.85 + 0.15 * math.sin(monde.t * 4)
            scene.points(self.pts, self.col, eclat, fixe=True, avance=1.0)
            scene.briller(self.pts[::12], (255, 200, 70), eclat * 0.5, fixe=True)
