"""Tout ce qu'on accroche au sapin, et ce qu'on pose dessous."""

import math

import numpy as np

from objets import build_balls, build_garland, build_gifts, build_star, rng
from particules import Particules
from reglages import T_BALLS, T_GARLAND, T_GIFTS, T_STAR

CONFETTIS = np.array([(255, 70, 70), (255, 215, 60), (80, 220, 120), (90, 160, 255), (240, 110, 240)])


def envoler(pts, monde):
    """Éloigne les décorations du sapin."""
    if monde.eclat < 0.01:
        return pts
    return pts * [1 + monde.eclat * 2.5, 1, 1 + monde.eclat * 2.5] + [0, monde.eclat ** 2 * 1.5, 0]


class Guirlande:
    def __init__(self, monde):
        self.pts, self.place = build_garland()
        self.nor = self.pts * [1, 0, 1]
        self.nor /= np.linalg.norm(self.nor, axis=1, keepdims=True)

    def dessiner(self, scene, monde):
        if monde.eclat > 0.93:
            return
        ok = self.place < (monde.t - T_GARLAND) / 2.0       # elle se déroule du haut vers le bas
        scene.points(envoler(self.pts[ok], monde), (220, 30, 40), scene.eclairer(self.nor[ok]))


class Cadeaux:
    def __init__(self, monde):
        self.liste = build_gifts()
        self.ouverts = {}                          # numéro du cadeau -> moment
        self.confettis = Particules(gravite=1.1, frein=1.2)

    def clic(self, colonne, ligne, scene, monde):
        """Ouvre le cadeau le plus proche du clic."""
        centres = np.array([c[0] for c in self.liste])
        col, lig, prof = scene.projeter(centres)
        distance = np.hypot((col - colonne) / 2, lig - ligne) + prof * 0.01
        i = int(distance.argmin())
        if distance[i] < scene.rows * 0.09 * scene.camera.zoom and monde.t > T_GIFTS + 2:
            self.ouvrir(i, monde)
            return True
        return False

    def ouvrir(self, i, monde):
        self.ouverts[i] = monde.t
        n = 260
        vit = rng.normal(0, 0.55, (n, 3)) + [0, 1.9, 0]
        couleurs = CONFETTIS[rng.integers(0, len(CONFETTIS), n)]
        self.confettis.ajouter(self.liste[i][0] + [0, 0.15, 0], vit, couleurs, rng.uniform(1.5, 3.5, n))

    def dessiner(self, scene, monde):
        for i, (centre, taille, pts, col, nor) in enumerate(self.liste):
            # Ils tombent du ciel l'un après l'autre
            age = monde.t - T_GIFTS - i * 0.25
            if age > 0:
                chute = max(0.0, 1 - age * 2.2) ** 2 * 2.5
                # Un cadeau ouvert saute, disparaît, puis un nouveau arrive
                depuis = monde.t - self.ouverts.get(i, -99)
                if depuis < 0.15:
                    pts = centre + (pts - centre) * (1 + depuis * 3)
                elif depuis < 6:
                    continue
                elif depuis < 6.6:
                    chute = (6.6 - depuis) * 4
                scene.points(pts + [0, chute, 0], col, scene.eclairer(nor))
        self.confettis.avancer(monde.dt)
        c = self.confettis
        scene.points(c.pos, c.col, np.sqrt(c.force), lettre="*")


class Boules:
    def __init__(self, monde):
        self.pts, self.col, self.nor, self.numero = build_balls()

    def dessiner(self, scene, monde):
        if monde.eclat > 0.93:
            return
        ok = self.numero < (monde.t - T_BALLS) * 12         # 12 boules par seconde
        scene.points(envoler(self.pts[ok], monde), self.col[ok], scene.eclairer(self.nor[ok]) * 1.1)


class Etoile:
    def __init__(self, monde):
        self.pts, self.col = build_star()

    def dessiner(self, scene, monde):
        if monde.t > T_STAR and monde.eclat <= 0.93:
            eclat = 0.85 + 0.15 * math.sin(monde.t * 4)
            pts = self.pts + [0, monde.eclat * 2, 0]
            scene.points(pts, self.col, eclat, fixe=True, avance=1.0)
            scene.briller(pts[::12], (255, 200, 70), eclat * 0.5, fixe=True)
