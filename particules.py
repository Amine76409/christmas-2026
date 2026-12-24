"""Des centaines de petites particules : confettis, étincelles..."""

import numpy as np


class Particules:
    def __init__(self, gravite, frein=0.6):
        self.gravite, self.frein = gravite, frein
        self.pos = np.zeros((0, 3))
        self.vit = np.zeros((0, 3))
        self.col = np.zeros((0, 3))
        self.vie = np.zeros((0, 2))            # âge, durée de vie

    def ajouter(self, pos, vit, col, duree):
        n = len(vit)
        self.pos = np.vstack([self.pos, np.broadcast_to(pos, (n, 3))])
        self.vit = np.vstack([self.vit, vit])
        self.col = np.vstack([self.col, np.broadcast_to(col, (n, 3))])
        self.vie = np.vstack([self.vie, np.stack([np.zeros(n), np.broadcast_to(duree, n)], 1)])

    def avancer(self, dt):
        self.vit *= np.exp(-self.frein * dt)
        self.vit[:, 1] -= self.gravite * dt
        self.pos += self.vit * dt
        self.vie[:, 0] += dt
        ok = self.vie[:, 0] < self.vie[:, 1]
        self.pos, self.vit, self.col, self.vie = (x[ok] for x in (self.pos, self.vit, self.col, self.vie))

    @property
    def force(self):
        """1 = vient de naître, 0 = va disparaître."""
        return 1 - self.vie[:, 0] / self.vie[:, 1]
