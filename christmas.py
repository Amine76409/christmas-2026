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
from reglages import BG, COLS, FPS, ROWS, TAILLE_LETTRE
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
        # La souris : tirer = tourner, molette = zoomer
        self.toile.bind("<Button-1>", self.on_appui)
        self.toile.bind("<B1-Motion>", self.on_tirer)
        self.toile.bind("<ButtonRelease-1>", self.on_lacher)
        self.root.bind("<MouseWheel>", lambda e: self.scene.camera.zoomer(e.delta))
        self.root.bind("<Button-4>", lambda e: self.scene.camera.zoomer(1))       # Linux
        self.root.bind("<Button-5>", lambda e: self.scene.camera.zoomer(-1))
        self.tick()
        self.root.mainloop()

    def on_appui(self, event):
        self.scene.camera.tenue = True
        self.scene.camera.vitesse = 0
        self.depart = self.avant = (event.x, event.y)

    def on_tirer(self, event):
        self.scene.camera.glisser(event.x - self.avant[0], event.y - self.avant[1], self.monde.dt)
        self.avant = (event.x, event.y)

    def on_lacher(self, event):
        self.scene.camera.tenue = False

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
        self.scene.camera.avancer(self.monde.dt)
        self.dessiner()
        self.afficher()
        passe = time.perf_counter() - debut
        self.root.after(max(1, round((1 / FPS - passe) * 1000)), self.tick)


if __name__ == "__main__":
    App()
