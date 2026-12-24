"""Le ciel de nuit : des étoiles qui scintillent et une lune."""

import numpy as np

from objets import rng


class Ciel:
    APRES = True              # dessiné à plat, derrière la 3D

    def __init__(self, monde):
        self.etoiles = rng.random((90, 3))

    def dessiner(self, scene, monde):
        # Les étoiles glissent un peu quand la caméra tourne
        glisse = scene.camera.angle * 0.05
        for x, y, h in self.etoiles:
            eclat = 0.55 + 0.45 * np.sin(monde.t * (1 + 2 * h) + h * 40)
            lettre = "+" if eclat > 0.9 else "."
            couleur = np.array((200, 210, 255)) * eclat
            scene.texte((x - glisse) % 1 * scene.cols, int(y * 0.6 * scene.rows), lettre, couleur)
        self.lune(scene)

    def lune(self, scene):
        x, y, r = scene.cols * 0.86, scene.rows * 0.17, scene.rows * 0.075
        for ligne in range(int(y - r), int(y + r) + 1):
            demi = np.sqrt(max(0, r * r - (ligne - y) ** 2)) * 2
            scene.texte(round(x - demi), ligne, "@" * round(2 * demi), (255, 245, 205))
