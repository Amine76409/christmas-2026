"""Le sapin et la neige au sol."""

import numpy as np

from formes import CENTRE, FORMES
from objets import build_ground, build_tree, rng, tree_radius
from reglages import T_GROUND, T_TREE


class Sapin:
    def __init__(self, monde):
        self.pts, self.col, self.nor = build_tree()
        # La neige se pose d'abord sur le bout des branches
        rayon = np.hypot(self.pts[:, 0], self.pts[:, 2]) / (tree_radius(self.pts[:, 1]) + 1e-6)
        self.seuil = rng.random(len(self.pts)) * 1.6 + (1 - np.clip(rayon, 0, 1)) * 2
        self.neige = 0.0
        # La métamorphose : chaque point voyage de la forme d'avant à la nouvelle
        self.formes = [(self.pts, self.col, self.nor)] + [self.preparer(f) for _, f in FORMES[1:]]
        self.avant = self.formes[0]
        self.debut = -99.0
        self.boum = -99.0
        self.vitesses = np.zeros_like(self.pts)
        self.retard = rng.random(len(self.pts))[:, None] * 0.8

    def preparer(self, fabriquer):
        pts, couleur = fabriquer(len(self.pts))
        nor = pts / (np.linalg.norm(pts, axis=1, keepdims=True) + 1e-6)
        col = np.array(couleur, np.float32) * rng.uniform(0.7, 1.0, (len(pts), 1))
        return (pts + CENTRE).astype(np.float32), col.astype(np.float32), nor.astype(np.float32)

    def exploser(self, monde):
        """Boum ! Tous les points partent, puis reviennent tout seuls."""
        self.boum = monde.t
        self.vitesses = rng.normal(0, 1.0, self.pts.shape) + self.nor * 1.2
        monde.eclat = 0.9
        return "BOUM !"

    def suivant(self, monde):
        self.avant = self.maintenant(monde)
        monde.forme = (monde.forme + 1) % len(FORMES)
        self.debut = monde.t
        return FORMES[monde.forme][0]

    def maintenant(self, monde):
        """Où sont les points en ce moment : (positions, couleurs, normales)."""
        forme = self.formes[monde.forme]
        if monde.forme == 0:
            forme = forme[0], self.enneiger(monde), forme[2]
        age = monde.t - self.debut
        if age > 2.6:
            return forme
        p = np.clip((age - self.retard) / 1.7, 0, 1)
        p = p * p * (3 - 2 * p)                               # départ et arrivée en douceur
        pts, col, nor = (a * (1 - p) + b * p for a, b in zip(self.avant, forme))
        # Au milieu du voyage, les points s'envolent en tourbillon
        vol = np.sin(np.pi * p[:, 0])
        a = vol * 1.5
        x, z = pts[:, 0] * (1 + vol * 0.6), pts[:, 2] * (1 + vol * 0.6)
        pts = np.stack([x * np.cos(a) - z * np.sin(a), pts[:, 1] + vol * 0.25, x * np.sin(a) + z * np.cos(a)], 1)
        return pts, col, nor

    def dessiner(self, scene, monde):
        # Le sapin pousse : on fait grandir les points de 0 à 1
        pousse = np.clip((monde.t - T_TREE) / 2.5, 0, 1) ** 0.7
        if pousse > 0:
            pts, col, nor = self.maintenant(monde)
            if FORMES[monde.forme][0] == "2026" and np.cos(scene.camera.angle) < 0:
                pts = pts * [-1, 1, 1]                    # vu de dos, on retourne le texte
            age = monde.t - self.boum
            if age < 3:
                # Loin très vite, une petite pause, puis le film à l'envers
                loin = (1 - np.exp(-age * 5)) * np.clip((3 - age) / 1.4, 0, 1) ** 2
                pts = pts + self.vitesses * loin * 0.9
                pts[:, 1] = np.abs(pts[:, 1])
            scene.points(pts * pousse, col, scene.eclairer(nor))
        # Les décorations s'envolent quand ce n'est plus un sapin
        if monde.t - self.boum < 2.2:
            return
        but = 0.0 if monde.forme == 0 and monde.t - self.debut > 1.6 or monde.forme == 0 and self.debut < 0 else 1.0
        monde.eclat += (but - monde.eclat) * min(1, monde.dt * 3.5)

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
