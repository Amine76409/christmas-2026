"""La neige qui tombe."""

import numpy as np

from objets import rng


class Neige:
    def __init__(self, monde):
        self.flocons = rng.random((250, 3))        # x, y, vitesse (0 à 1)

    def dessiner(self, scene, monde):
        x, y, v = self.flocons.T
        y += (0.05 + 0.1 * v) * monde.dt
        x += np.sin(monde.t + v * 6) * 0.01 * monde.dt
        x %= 1
        y %= 1
        for a, b, c in self.flocons:
            scene.texte(a * scene.cols, int(b * scene.rows), "*" if c > 0.5 else ".", (230, 235, 250))
