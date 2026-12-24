"""Un petit train qui tourne autour du sapin."""

import numpy as np

from objets import build_boite, rng
from reglages import T_GIFTS

RAYON = 1.35
VITESSE = 0.55


def tourner(pts, a):
    c, s = np.cos(a), np.sin(a)
    x, y, z = pts.T
    return np.stack([x * c + z * s, y, -x * s + z * c], 1)


class Train:
    def __init__(self, monde):
        # Les rails : deux cercles et des planches
        a = rng.uniform(0, 2 * np.pi, 1600)
        r = RAYON + np.where(rng.random(1600) > 0.5, 0.05, -0.05)
        self.rails = np.stack([r * np.cos(a), np.full(1600, 0.01), r * np.sin(a)], 1)
        self.wagons = []
        for i, couleur in enumerate([(220, 40, 40), (50, 120, 230), (250, 190, 40), (60, 190, 90)]):
            pts, nor = build_boite(0.15, 0.12, 0.26, 420)
            col = np.tile(np.array(couleur, np.float32), (420, 1))
            if i == 0:                                      # la locomotive : cabine et cheminée
                p1, n1 = build_boite(0.15, 0.13, 0.10, 220)
                p2, n2 = build_boite(0.05, 0.12, 0.05, 90)
                pts = np.vstack([pts, p1 + [0, 0.12, 0.08], p2 + [0, 0.11, -0.08]])
                nor = np.vstack([nor, n1, n2])
                col = np.vstack([col, np.tile((160, 25, 30), (220, 1)), np.tile((90, 90, 100), (90, 1))])
            self.wagons.append((pts + [0, 0.11, 0], nor, col))
        self.vapeur = []                                     # [position, âge]

    def dessiner(self, scene, monde):
        if monde.t < T_GIFTS:
            return
        scene.points(self.rails, (150, 130, 110), 0.7)
        for i, (pts, nor, col) in enumerate(self.wagons):
            a = -monde.t * VITESSE + i * 0.23
            place = np.array([RAYON * np.cos(a), 0, RAYON * np.sin(a)])
            scene.points(tourner(pts, -a) + place, col, scene.eclairer(tourner(nor, -a)))
            if i == 0:
                self.fumer(scene, monde, place)

    def fumer(self, scene, monde, place):
        if len(self.vapeur) < 40 and rng.random() < monde.dt * 14:
            self.vapeur.append([place + [0, 0.32, 0] + rng.normal(0, 0.01, 3), 0.0])
        for v in self.vapeur:
            v[0] = v[0] + np.array([0, 0.22, 0]) * monde.dt + rng.normal(0, 0.004, 3)
            v[1] += monde.dt
        self.vapeur = [v for v in self.vapeur if v[1] < 1.8]
        for pos, age in self.vapeur:
            scene.points(pos[None], (225, 225, 235), 1 - age / 2.2, lettre="%o*."[min(3, int(age * 2.2))])
