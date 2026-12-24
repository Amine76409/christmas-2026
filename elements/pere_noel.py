"""Le Père Noël traverse le ciel avec ses rennes."""

import math

from reglages import T_BALLS

RENNE = [[r" ,)/", r"(')--.", r" /| |\\"], [r" ,)/", r"(')--.", r"  |/|/"]]
TRAINEAU = [r"      .-.   __ ", r"~~~~~(o_o)_(##)", r"  \\__|HO|____/)", r"  (___________/ "]


class PereNoel:
    APRES = True

    def __init__(self, monde):
        self.depart = T_BALLS + 4

    def suivant(self, monde):
        self.depart = monde.t
        return "Ho ho ho !"

    def dessiner(self, scene, monde):
        age = monde.t - self.depart
        x = scene.cols - age * 22                       # il va vers la gauche
        if age < 0 or x < -60:
            if age > 45:                                # il revient de temps en temps
                self.depart = monde.t
            return
        for i in range(4):
            # Chaque renne galope un peu en décalé
            y = self.hauteur(scene, x + i * 8)
            for j, ligne in enumerate(RENNE[int(monde.t * 6 + i) % 2]):
                scene.texte(x + i * 8, y + j, ligne, (200, 150, 95))
        # Rodolphe a le nez rouge qui brille
        nez = self.hauteur(scene, x) + 1
        scene.texte(x - 1, nez, "o", (255, 50, 50))
        y = self.hauteur(scene, x + 32) - 1
        for j, ligne in enumerate(TRAINEAU):
            scene.texte(x + 32, y + j, ligne, [(255, 255, 255), (255, 215, 190), (230, 45, 45), (210, 150, 50)][j])
        for i in range(24):                             # la poussière magique
            fin = x + 49 + i * 1.5
            if (i * 7 + int(monde.t * 12)) % 3 == 0:
                scene.texte(fin, y + 2 + (i * 5) % 3 - 1, "*" if i < 9 else ".", (255, 225 - i * 5, 120))

    def hauteur(self, scene, x):
        """Une trajectoire en forme de vague."""
        return int(scene.rows * 0.17 + 3 * math.sin(x * 0.045))
