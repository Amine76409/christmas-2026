"""Le moteur 3D : des points dans l'espace vers des lettres sur l'écran."""

import math

import numpy as np
from PIL import Image, ImageFilter

from reglages import BG, SHADES, SPIN

LUMIERE = np.array([0.45, 0.55, -0.70], np.float32)       # d'où vient la lumière
LETTRES = np.array([ord(c) - 32 for c in SHADES], np.uint8)


class Camera:
    def __init__(self):
        self.angle = 0.0          # tour autour du sapin
        self.hauteur = 0.45       # 0 = de face, 1 = d'en haut
        self.zoom = 1.0
        self.vitesse = SPIN       # tours automatiques
        self.tenue = False        # True = on la tient avec la souris

    def avancer(self, dt):
        if not self.tenue:
            self.angle += self.vitesse * dt
            # Après un lancer, elle ralentit et reprend sa vitesse normale
            self.vitesse += (SPIN - self.vitesse) * min(1, dt * 0.8)

    def glisser(self, dx, dy, dt):
        self.angle += dx * 0.008
        self.vitesse = dx * 0.008 / max(dt, 0.01)
        self.hauteur = min(1.3, max(-0.05, self.hauteur + dy * 0.004))

    def zoomer(self, sens):
        self.zoom = min(3.0, max(0.5, self.zoom * (1.12 if sens > 0 else 1 / 1.12)))


class Scene:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.camera = Camera()
        self.chars = np.zeros((rows, cols), np.uint8)
        self.color = np.zeros((rows, cols, 3), np.float32)
        self.libre = np.ones((rows, cols), bool)          # cases encore vides
        self.paquets = []
        self.voile = np.zeros((1, 1, 3), np.float32)      # lumière ajoutée dans le ciel (aurore)
        # Le halo : une petite image floue derrière les lettres
        self.halo = np.zeros((rows, cols // 2, 3), np.float32)

    def vider(self):
        self.halo[:] = 0
        # La lune éclaire le ciel
        self.halo[round(self.rows * 0.17), round(self.cols * 0.43)] = (255, 240, 190)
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

    def briller(self, pts, couleurs, force, fixe=False):
        """Ces points éclairent l'air autour d'eux."""
        if len(pts) == 0:
            return
        col, lig, _ = self.projeter(pts, fixe)
        c, l = (col / 2).astype(int), lig.astype(int)
        ok = (c >= 0) & (c < self.halo.shape[1]) & (l >= 0) & (l < self.rows)
        lumiere = np.broadcast_to(couleurs, (len(pts), 3)) * np.broadcast_to(force, len(pts))[:, None]
        np.add.at(self.halo, (l[ok], c[ok]), lumiere[ok])

    def fond(self, taille):
        """L'image derrière les lettres : couleur de la nuit + halos flous."""
        brut = Image.fromarray(np.clip(self.halo, 0, 255).astype(np.uint8))
        serre = np.asarray(brut.filter(ImageFilter.GaussianBlur(1.2)), np.float32)
        large = np.asarray(brut.filter(ImageFilter.GaussianBlur(5)), np.float32)
        nuit = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        # Derrière chaque lettre, un peu de sa couleur
        vide = self.libre[:, : 2 * brut.width : 2, None]           # l'aurore reste derrière les objets
        teinte = (self.color[:, : 2 * brut.width : 2] + self.color[:, 1 : 2 * brut.width : 2]) * 0.17
        image = np.clip(nuit + teinte + serre * 1.6 + large * 3.0 + self.voile * vide, 0, 255).astype(np.uint8)
        return Image.fromarray(image).resize(taille, Image.BICUBIC)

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
