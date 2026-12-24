"""Une aurore boréale : de grands rideaux de lumière."""

import numpy as np


class Aurore:
    def __init__(self, monde):
        self.but = self.force = 0.0

    def suivant(self, monde):
        self.but = 1.0 - self.but
        return "Aurore boréale" if self.but else "Fin de l'aurore"

    def dessiner(self, scene, monde):
        self.force += (self.but - self.force) * min(1, monde.dt * 1.2)
        if self.force < 0.02:
            scene.voile = np.zeros((1, 1, 3), np.float32)
            return
        t = monde.t
        rows, cols = scene.halo.shape[:2]
        y, x = np.mgrid[0:rows, 0:cols].astype(np.float32)
        x, y = x / cols + scene.camera.angle * 0.03, y / rows
        voile = np.zeros((rows, cols, 3), np.float32)
        for i, couleur in enumerate([(30, 255, 140), (70, 130, 255), (220, 60, 220)]):
            bas = 0.45 + 0.05 * i + 0.10 * np.sin(x * (5 + i) + t * 0.4 + i * 2) + 0.04 * np.sin(x * 13 - t * 0.6)
            haut = bas - y                             # hauteur au-dessus du bas du rideau
            rideau = np.where(haut > 0, np.exp(-haut * 5), np.exp(haut * 40))
            plis = 0.6 + 0.4 * np.sin(x * 60 + np.sin(x * 6 + t) * 5 + t * 1.3)
            voile += (rideau * plis)[..., None] * np.array(couleur, np.float32)
        scene.voile = voile * self.force * 0.45
