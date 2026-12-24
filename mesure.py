"""
Mesure la vitesse : combien de temps pour chaque élément ?

Lancer :  python mesure.py
"""

import time

from elements import ELEMENTS
from monde import Monde
from moteur import Scene
from reglages import COLS, ROWS

IMAGES = 40


def chrono(nom, action):
    debut = time.perf_counter()
    for _ in range(IMAGES):
        action()
    ms = (time.perf_counter() - debut) / IMAGES * 1000
    print(f"{nom:<14} {ms:6.2f} ms")
    return ms


if __name__ == "__main__":
    monde, scene = Monde(), Scene(COLS, ROWS)
    monde.t, monde.dt = 30.0, 1 / 30
    elements = [Element(monde) for Element in ELEMENTS]
    total = sum(chrono(type(e).__name__, lambda: (scene.vider(), e.dessiner(scene, monde))) for e in elements)

    def tout():
        scene.vider()
        for e in elements:
            if not getattr(e, "APRES", False):
                e.dessiner(scene, monde)
        scene.finir()

    print("-" * 24)
    chrono("IMAGE ENTIÈRE", tout)
