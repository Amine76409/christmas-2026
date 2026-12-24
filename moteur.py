"""Le moteur 3D : des points dans l'espace vers des lettres sur l'écran."""

import math

import numpy as np

from reglages import SHADES

LUMIERE = np.array([0.45, 0.55, -0.70], np.float32)       # d'où vient la lumière
LETTRES = np.array([ord(c) - 32 for c in SHADES], np.uint8)


class Camera:
    def __init__(self):
        self.angle = 0.0          # tour autour du sapin
        self.hauteur = 0.45       # 0 = de face, 1 = d'en haut
        self.zoom = 1.0


class Scene:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.camera = Camera()
        self.chars = np.zeros((rows, cols), np.uint8)
        self.color = np.zeros((rows, cols, 3), np.float32)
        self.libre = np.ones((rows, cols), bool)          # cases encore vides
        self.paquets = []

    def vider(self):
        self.chars[:] = 0
        self.color[:] = 0
        self.libre[:] = True
        self.paquets = []

    def tourner(self, x, z, fixe=False):
        """Fait tourner autour de l'axe vertical. fixe = toujours face à nous."""
        if fixe:
            return x, z
        c, s = math.cos(self.camera.angle), math.sin(self.camera.angle)
        return x * c - z * s, x * s + z * c

    def projeter(self, pts, fixe=False):
        """Renvoie (colonne, ligne, profondeur) de chaque point."""
        x, z = self.tourner(pts[:, 0], pts[:, 2], fixe)
        y = pts[:, 1] - 0.9
        c, s = math.cos(self.camera.hauteur), math.sin(self.camera.hauteur)
        prof = z * c - y * s + 4.0
        f = 1.42 * self.rows * self.camera.zoom / np.maximum(prof, 0.3)
        col = self.cols / 2 + x * f * 2                   # une lettre est 2 fois plus haute que large
        lig = self.rows / 2 + 2 - (y * c + z * s) * f
        return col, lig, prof

    def eclairer(self, normales, fixe=False):
        """Plus clair du côté de la lumière. normales = vers où regarde chaque point."""
        x, z = self.tourner(normales[:, 0], normales[:, 2], fixe)
        lum = x * LUMIERE[0] + normales[:, 1] * LUMIERE[1] + z * LUMIERE[2]
        return np.clip(0.55 + 0.5 * lum, 0.25, 1.0)

    def points(self, pts, couleurs, lum, fixe=False, avance=0.0, lettre=None):
        """Ajoute un nuage de points. avance = le rapproche un peu de nous."""
        if len(pts) == 0:
            return
        col, lig, prof = self.projeter(pts, fixe)
        lum = np.broadcast_to(np.asarray(lum, np.float32), len(pts))
        couleurs = np.broadcast_to(np.asarray(couleurs, np.float32), (len(pts), 3))
        if lettre is None:
            niveau = np.clip((lum * (len(LETTRES) - 1)).astype(int), 1, len(LETTRES) - 1)
            lettres = LETTRES[niveau]
        else:
            lettres = np.full(len(pts), ord(lettre) - 32, np.uint8)
        ok = (col >= 0) & (col < self.cols) & (lig >= 0) & (lig < self.rows) & (prof > 0.4)
        self.paquets.append((col[ok].astype(np.int32), lig[ok].astype(np.int32), prof[ok] - avance,
                             (couleurs * lum[:, None])[ok], lettres[ok]))

    def finir(self):
        """Dessine tout du plus loin au plus proche : le plus proche gagne."""
        if not self.paquets:
            return
        col, lig, prof, rgb, lettres = (np.concatenate(p) for p in zip(*self.paquets))
        ordre = np.argsort(-prof)
        case = lig[ordre], col[ordre]
        self.chars[case] = lettres[ordre]
        self.color[case] = rgb[ordre]
        self.libre[case] = False
        self.paquets = []

    def texte(self, colonne, ligne, texte, couleur, devant=False):
        """Écrit un texte à plat. Par défaut, il passe derrière la 3D."""
        for i, lettre in enumerate(texte):
            c = int(colonne) + i
            if lettre != " " and 0 <= c < self.cols and 0 <= ligne < self.rows:
                if devant or self.libre[ligne, c]:
                    self.chars[ligne, c] = ord(lettre) - 32
                    self.color[ligne, c] = couleur
                    self.libre[ligne, c] = False
