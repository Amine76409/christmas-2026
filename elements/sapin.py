"""Le sapin et la neige au sol."""

import numpy as np

from objets import build_ground, build_tree, rng, tree_radius
from reglages import T_GROUND, T_TREE


class Sapin:
    def __init__(self, monde):
        self.pts, self.col, self.nor = build_tree()
        # La neige se pose d'abord sur le bout des branches
        rayon = np.hypot(self.pts[:, 0], self.pts[:, 2]) / (tree_radius(self.pts[:, 1]) + 1e-6)
        self.seuil = rng.random(len(self.pts)) * 1.6 + (1 - np.clip(rayon, 0, 1)) * 2
        self.neige = 0.0

    def dessiner(self, scene, monde):
        # Le sapin pousse : on fait grandir les points de 0 à 1
        pousse = np.clip((monde.t - T_TREE) / 2.5, 0, 1) ** 0.7
        if pousse > 0:
            scene.points(self.pts * pousse, self.enneiger(monde), scene.eclairer(self.nor))

    def enneiger(self, monde):
        """Plus le temps passe, plus le sapin devient blanc."""
        self.neige = min(1.0, self.neige + monde.dt * monde.neige / 60)
        blanc = np.clip((self.neige - self.seuil) * 6, 0, 0.92)[:, None]
        return self.col * (1 - blanc) + np.array((235, 242, 255), np.float32) * blanc


class Sol:
    def __init__(self, monde):
        self.pts, self.col = build_ground()
        self.ordre = rng.random(len(self.pts))
        # Des petites dunes : un peu plus clair, un peu plus sombre
        x, z = self.pts[:, 0], self.pts[:, 2]
        self.clair = 0.42 + 0.12 * np.sin(x * 5 + np.sin(z * 4) * 1.5) + 0.08 * rng.random(len(x))

    def dessiner(self, scene, monde):
        ok = self.ordre < monde.t - T_GROUND
        scene.points(self.pts[ok], self.col[ok], self.clair[ok])
