"""Un bonhomme de neige qui te suit du regard et qui fait coucou."""

import math

import numpy as np

from elements.train import tourner
from objets import rng
from reglages import T_BALLS


def boule(rayon, y, n):
    d = rng.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return d * rayon + [0, y, 0], d


class Bonhomme:
    PLACE = np.array([-1.45, 0, 1.05])

    def __init__(self, monde):
        corps = [boule(0.24, 0.20, 1000), boule(0.17, 0.52, 700), boule(0.12, 0.77, 500)]
        self.pts = np.vstack([p for p, _ in corps])
        self.nor = np.vstack([n for _, n in corps])
        # Le visage regarde vers -z, c'est-à-dire vers nous
        self.noir = np.array([(-0.045, 0.80, -0.12), (0.045, 0.80, -0.12), (0, 0.58, -0.18),
                              (0, 0.50, -0.18), (0, 0.42, -0.17)])
        self.nez = np.stack([np.zeros(25), np.full(25, 0.765), -0.11 - np.linspace(0, 0.14, 25)], 1)
        a, h = rng.uniform(0, 2 * np.pi, 500), rng.random(500)
        r = np.where(h < 0.2, 0.15, 0.085)
        self.chapeau = np.stack([r * np.cos(a), 0.86 + h * 0.17, r * np.sin(a)], 1)
        a = rng.uniform(0, 2 * np.pi, 260)
        self.echarpe = np.stack([0.135 * np.cos(a), 0.66 + rng.uniform(-0.02, 0.02, 260), 0.135 * np.sin(a)], 1)

    def dessiner(self, scene, monde):
        age = monde.t - T_BALLS - 1
        if age < 0:
            return
        gonfle = min(1.0, age * 1.5)
        a = scene.camera.angle                     # il tourne pour rester face à nous

        def placer(pts, rebond=0.0):
            return tourner(np.asarray(pts) * gonfle, a) + self.PLACE + [0, rebond, 0]

        saut = abs(math.sin(monde.t * 3)) * 0.03 + monde.rythme * 0.09      # il danse !
        scene.points(placer(self.pts, saut), (240, 245, 255), scene.eclairer(self.nor, fixe=True))
        scene.points(placer(self.noir, saut), (25, 25, 30), 1.0, avance=0.05, lettre="@")
        scene.points(placer(self.nez, saut), (255, 140, 40), 1.0, avance=0.05, lettre="#")
        scene.points(placer(self.chapeau, saut), (70, 70, 90), 0.9)
        scene.points(placer(self.echarpe, saut), (220, 40, 50), 0.9, avance=0.03)
        # Les bras : le droit fait coucou
        s = np.linspace(0, 1, 30)[:, None]
        coucou = 0.9 + 0.45 * math.sin(monde.t * 6)
        for cote, angle in ((1, coucou), (-1, -0.3)):
            bout = np.array([cote * math.cos(angle) * 0.26, math.sin(angle) * 0.26, 0])
            scene.points(placer(np.array([cote * 0.15, 0.55, 0]) + s * bout, saut), (150, 100, 60), 0.9)
