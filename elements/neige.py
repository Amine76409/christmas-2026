"""La neige, en 3D : les flocons passent devant et derrière le sapin."""

import numpy as np

from objets import rng

TEMPS = [("Neige douce", 500, 0.25, 0.0), ("Tempête", 1400, 0.9, 1.6), ("Pas de neige", 0, 0.25, 0.0)]
LARGE, HAUT = 2.3, 3.0


class Neige:
    def __init__(self, monde):
        n = max(t[1] for t in TEMPS)
        self.pts = rng.uniform((-LARGE, 0, -LARGE), (LARGE, HAUT, LARGE), (n, 3))
        self.v = rng.uniform(0.6, 1.4, n)
        self.numero = 0

    def suivant(self, monde):
        self.numero = (self.numero + 1) % len(TEMPS)
        return TEMPS[self.numero][0]

    def dessiner(self, scene, monde):
        _, n, chute, vent = TEMPS[self.numero]
        monde.neige = n / 500
        p, v = self.pts, self.v
        p[:, 1] -= chute * v * monde.dt
        p[:, 0] += (vent * v + 0.08 * np.sin(monde.t * 1.5 + v * 20)) * monde.dt
        p[:, 2] += 0.08 * np.cos(monde.t * 1.2 + v * 30) * monde.dt
        # Un flocon arrivé en bas repart d'en haut
        p[:, 1] %= HAUT
        p[:, 0] = (p[:, 0] + LARGE) % (2 * LARGE) - LARGE
        p[:, 2] = (p[:, 2] + LARGE) % (2 * LARGE) - LARGE
        gros = v[:n] > 1.05
        scene.points(p[:n][gros], (240, 245, 255), 1.0, lettre="*")
        scene.points(p[:n][~gros], (190, 205, 235), 1.0, lettre=".")
