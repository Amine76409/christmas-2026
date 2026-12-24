"""Des feux d'artifice derrière le sapin."""

import numpy as np

from objets import rng
from particules import Particules

COULEURS = np.array([(255, 80, 80), (255, 210, 80), (90, 255, 140), (100, 170, 255), (255, 110, 240), (255, 255, 255)])


class Feux:
    def __init__(self, monde):
        self.fusees = []                       # [x, y, z, hauteur, départ, couleur]
        self.eclats = Particules(gravite=0.45, frein=1.5)

    def suivant(self, monde):
        self.lancer(6, monde)
        return "Feux d'artifice !"

    def lancer(self, nombre, monde):
        for i in range(nombre):
            self.fusees.append([rng.uniform(-3.2, 3.2), 0.0, rng.uniform(1.8, 3.2), rng.uniform(1.0, 2.0),
                                monde.t + i * 0.3 + rng.uniform(0, 0.2), COULEURS[rng.integers(0, 6)]])

    def exploser(self, x, y, z, couleur):
        n = 230
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        forme = rng.integers(0, 3)
        if forme == 0:                         # une boule
            d *= rng.uniform(1.5, 1.9, (n, 1))
        elif forme == 1:                       # un anneau
            d[:, 1] *= 0.12
            d *= 1.9
        else:                                  # une boule dans une boule
            d *= np.where(rng.random((n, 1)) > 0.4, 1.8, 0.8)
        autre = COULEURS[rng.integers(0, 6)]
        couleurs = np.where(rng.random((n, 1)) > 0.3, couleur, autre)
        self.eclats.ajouter((x, y, z), d, couleurs, rng.uniform(1.0, 2.2, n))

    def dessiner(self, scene, monde):
        if monde.minuit:
            monde.minuit = False
            self.lancer(45, monde)             # le grand spectacle de minuit
        reste = []
        for f in self.fusees:
            x, _, z, haut, depart, couleur = f
            age = monde.t - depart
            y = haut * (1 - (1 - min(1, age / 0.9)) ** 2)
            if age > 0.9:
                self.exploser(x, haut, z, couleur)
                continue
            reste.append(f)
            if age > 0:
                queue = np.array([(x, y - k * 0.05, z) for k in range(6) if y > k * 0.05])
                scene.points(queue, (255, 220, 150), 1.0, fixe=True, lettre="|")
        self.fusees = reste
        e = self.eclats
        e.avancer(monde.dt)
        force = e.force
        vif = force > 0.35
        scene.points(e.pos[vif], e.col[vif], 1.0, fixe=True, lettre="*")
        scene.points(e.pos[~vif], e.col[~vif], force[~vif] * 2.5, fixe=True, lettre=".")
        scene.briller(e.pos[::3], e.col[::3], force[::3] * 0.35, fixe=True)
