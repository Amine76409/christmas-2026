"""La guirlande électrique : 110 ampoules de couleur."""

import colorsys

import numpy as np

from elements.decorations import envoler
from objets import tree_radius
from reglages import T_GARLAND

COULEURS = np.array([(255, 60, 60), (70, 255, 110), (80, 140, 255), (255, 210, 60), (255, 90, 230)], np.float32)
MODES = ["Vague", "Clignotant", "Arc-en-ciel", "Étincelles"]


class Lumieres:
    def __init__(self, monde):
        n = 110
        s = np.linspace(0, 1, n)
        y = 1.55 - s * 1.30
        a = s * 7.5 * 2 * np.pi + 1
        r = tree_radius(y) + 0.045
        self.pts = np.stack([r * np.cos(a), y, r * np.sin(a)], 1)
        self.place = s
        self.numero = np.arange(n)
        self.arc = np.array([colorsys.hsv_to_rgb(i / 60, 0.75, 1) for i in range(60)], np.float32) * 255
        self.mode = 0

    def suivant(self, monde):
        self.mode = (self.mode + 1) % len(MODES)
        return MODES[self.mode]

    def allumer(self, monde):
        """Renvoie la couleur et la force de chaque ampoule."""
        t = monde.t
        couleurs = COULEURS[self.numero % 5]
        if monde.note >= 0:                     # avec la musique : une couleur par note
            allumees = (self.numero + monde.note) % 3 == 0
            return couleurs, 0.15 + np.where(allumees, 1.1, 0.25) * monde.rythme
        if self.mode == 0:
            force = 0.35 + 0.65 * np.sin(self.place * 14 - t * 4) ** 2
        elif self.mode == 1:
            force = np.where((self.numero + int(t * 2.5)) % 2, 1.0, 0.2)
        elif self.mode == 2:
            couleurs = self.arc[(self.place * 90 - t * 25).astype(int) % 60]
            force = np.ones(len(self.place))
        else:
            force = 0.25 + 0.75 * (np.sin(t * 7 + self.numero * 12.9898) > 0.75)
        return couleurs, force

    def dessiner(self, scene, monde):
        if monde.eclat > 0.93:
            return
        ok = self.place < (monde.t - T_GARLAND) / 2.0
        pts = envoler(self.pts[ok], monde)
        couleurs, force = self.allumer(monde)
        scene.points(pts, couleurs[ok], force[ok], avance=0.08, lettre="@")
        scene.briller(pts, couleurs[ok], force[ok] * 0.8)
