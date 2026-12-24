"""Un message en lettres d'or qui tourne autour du sapin."""

import numpy as np
from PIL import Image, ImageDraw

from rendu import charger_police
from reglages import T_BALLS

RAYON = 1.12
HAUTEUR = 0.40                    # taille des lettres dans la scène


def points_du_texte(texte, taille=26):
    """Les pixels allumés d'un texte : (x, y, largeur, hauteur)."""
    police = charger_police(taille)
    larg = int(police.getlength(texte)) + 2
    haut = sum(police.getmetrics())
    img = Image.new("L", (larg, haut))
    ImageDraw.Draw(img).text((1, 0), texte, fill=255, font=police)
    y, x = np.nonzero(np.asarray(img) > 100)
    return x, y - y.min(), larg, int(np.ptp(y)) + 1


class Message:
    def __init__(self, monde):
        self.visible = True
        self.ecrire("JOYEUX NOEL  2026  ")

    def ecrire(self, texte):
        x, y, larg, haut = points_du_texte(texte)
        unite = HAUTEUR / haut
        # On répète le texte pour faire tout le tour
        tour = 2 * np.pi * RAYON
        fois = max(1, round(tour / (larg * unite)))
        pts = []
        for i in range(fois):
            for dx, dy in ((0, 0), (0.5, 0), (0, 0.5), (0.5, 0.5)):       # 4 points par pixel
                a = ((x + dx) / larg + i) / fois * 2 * np.pi
                pts.append(np.stack([np.cos(a), -(y + dy) * unite, np.sin(a)], 1))
        self.pts = np.vstack(pts)

    def suivant(self, monde):
        self.visible = not self.visible
        return "Message affiché" if self.visible else "Message caché"

    def dessiner(self, scene, monde):
        age = monde.t - T_BALLS - 3
        if age < 0 or not self.visible or monde.eclat > 0.5:
            return
        a = -monde.t * 0.25
        c, s = np.cos(a), np.sin(a)
        rayon = RAYON * (1 + 2 * max(0, 1 - age) ** 2)         # il arrive de loin
        x, y, z = self.pts.T
        vague = 0.05 * np.sin(np.arctan2(z, x) * 3 + monde.t * 2)
        pts = np.stack([(x * c - z * s) * rayon, y + 1.0 + vague, (x * s + z * c) * rayon], 1)
        # On ne garde que le côté face à nous : derrière, on le lirait à l'envers
        _, devant = scene.tourner(pts[:, 0], pts[:, 2])
        ok = devant < 0.15
        eclat = 0.8 + 0.2 * np.sin(x[ok] * 6 + monde.t * 5)
        scene.points(pts[ok], (255, 215, 90), eclat, lettre="#")
        scene.briller(pts[ok][::25], (255, 190, 60), 0.04)
