"""Tests de la scène (pas besoin d'écran).  Lancer :  python -m unittest"""

import unittest
from datetime import datetime

import numpy as np

from elements import ELEMENTS
from elements.compteur import ecrire
from formes import FORMES
from monde import Monde
from moteur import Scene
from musique import MORCEAUX, composer, lire
from options import lire_options
from particules import Particules
from rendu import Lettres


def image(scene, monde, elements):
    scene.vider()
    for e in elements:
        if not getattr(e, "APRES", False):
            e.dessiner(scene, monde)
    scene.finir()
    for e in elements:
        if getattr(e, "APRES", False):
            e.dessiner(scene, monde)


class TestScene(unittest.TestCase):
    def test_toute_la_scene(self):
        for cols, rows in [(60, 24), (170, 60), (275, 77)]:
            monde, scene = Monde(), Scene(cols, rows)
            elements = [E(monde) for E in ELEMENTS]
            for i in range(30):
                monde.t, monde.dt = i * 0.9, 0.05
                scene.camera.zoom = 0.5 + i * 0.08
                scene.camera.avancer(0.3)
                if i % 5 == 4:
                    for e in elements:
                        if hasattr(e, "suivant"):
                            e.suivant(monde)
                image(scene, monde, elements)
                self.assertTrue(np.isfinite(scene.color).all())
                self.assertLess(scene.chars.max(), 95)
            taille = (cols * 7, rows * 15)
            self.assertEqual(scene.fond(taille).size, taille)

    def test_le_plus_proche_gagne(self):
        scene = Scene(40, 20)
        scene.points(np.array([[0, 0.9, 1.0]]), (255, 0, 0), 1.0, lettre="A")
        scene.points(np.array([[0, 0.9, 1.0]]), (0, 255, 0), 1.0, avance=0.5, lettre="B")
        scene.finir()
        self.assertIn(ord("B") - 32, scene.chars)
        self.assertNotIn(ord("A") - 32, scene.chars)

    def test_ouvrir_un_cadeau(self):
        monde, scene = Monde(), Scene(170, 60)
        cadeaux = next(E for E in ELEMENTS if E.__name__ == "Cadeaux")(monde)
        monde.t = 20
        col, lig, _ = scene.projeter(cadeaux.liste[2][0][None])
        self.assertTrue(cadeaux.clic(col[0], lig[0], scene, monde))
        self.assertIn(2, cadeaux.ouverts)
        self.assertFalse(cadeaux.clic(1, 1, scene, monde))

    def test_formes(self):
        for nom, fabriquer in FORMES[1:]:
            pts, _ = fabriquer(500)
            self.assertEqual(pts.shape, (500, 3), nom)
            self.assertLess(np.abs(pts).max(), 1.6, nom)

    def test_particules_disparaissent(self):
        p = Particules(1.0)
        p.ajouter((0, 0, 0), np.ones((10, 3)), (1, 2, 3), 1.0)
        for _ in range(30):
            p.avancer(0.05)
        self.assertEqual(len(p.pos), 0)


class TestReste(unittest.TestCase):
    def test_compte_a_rebours(self):
        self.assertEqual(ecrire(datetime(2026, 12, 24, 23, 59, 50)), "NOEL DANS 00 h 00 min 10 s")
        self.assertIn("JOYEUX NOEL", ecrire(datetime(2026, 12, 25, 10)))
        self.assertEqual(ecrire(datetime(2026, 12, 30, 0)), "LA NOUVELLE ANNEE DANS 2 j 00 h 00 min 00 s")
        self.assertIn("BONNE ANNEE 2027", ecrire(datetime(2027, 1, 1, 0, 0, 1)))

    def test_musique(self):
        for i, (nom, melodie, accords, mesure, _) in enumerate(MORCEAUX):
            # La mélodie et les accords doivent durer pareil
            self.assertEqual(sum(d for _, d in lire(melodie)), len(accords.split()) * mesure, nom)
            piste, debuts = composer(i)
            self.assertLessEqual(np.abs(piste).max(), 1)
            self.assertEqual(len(debuts), len(lire(melodie)))

    def test_message_sans_accents(self):
        self.assertEqual(lire_options(["--message", "Noël à été"]).message, "Noel a ete")

    def test_lettres(self):
        lettres = Lettres(12)
        img = lettres.image(np.zeros((5, 8), np.uint8), np.zeros((5, 8, 3)), "#000000")
        self.assertEqual(img.size, (8 * lettres.larg, 5 * lettres.haut))


if __name__ == "__main__":
    unittest.main()
