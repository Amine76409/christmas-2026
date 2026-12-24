"""
Christmas 2026 : un sapin de Noël en ASCII art 3D qui tourne.

Le sapin pousse, puis la neige au sol, l'étoile, la guirlande,
les cadeaux et les boules apparaissent les uns après les autres.

Lancer :  python christmas.py
Quitter : touche Échap (ou fermer la fenêtre)
"""

import time
import tkinter as tk

from PIL import ImageTk

from elements import ELEMENTS
from monde import Monde
from moteur import Scene
from reglages import BG, COLS, FPS, ROWS, SPIN, TAILLE_LETTRE
from rendu import Lettres


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Christmas Tree 2026")
        self.root.configure(bg=BG)
        self.lettres = Lettres(TAILLE_LETTRE)
        self.photo = ImageTk.PhotoImage("RGB", (COLS * self.lettres.larg, ROWS * self.lettres.haut))
        self.toile = tk.Label(self.root, image=self.photo, bd=0, bg=BG)
        self.toile.pack()
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.monde = Monde()
        self.scene = Scene(COLS, ROWS)
        self.elements = [Element(self.monde) for Element in ELEMENTS]
        self.tick()
        self.root.mainloop()

    def dessiner(self):
        self.scene.vider()
        for element in self.elements[:-1]:
            element.dessiner(self.scene, self.monde)
        self.scene.finir()
        self.elements[-1].dessiner(self.scene, self.monde)      # la neige, à plat

    def afficher(self):
        self.photo.paste(self.lettres.image(self.scene.chars, self.scene.color, BG))

    def tick(self):
        debut = time.perf_counter()
        self.monde.avancer()
        self.scene.camera.angle = self.monde.t * SPIN
        self.dessiner()
        self.afficher()
        passe = time.perf_counter() - debut
        self.root.after(max(1, round((1 / FPS - passe) * 1000)), self.tick)


if __name__ == "__main__":
    App()
