"""
Christmas 2026 : un sapin de Noël en ASCII art 3D qui tourne.

Le sapin pousse, puis la neige au sol, l'étoile, la guirlande,
les cadeaux et les boules apparaissent les uns après les autres.

Lancer :  python christmas.py
Aide    : touche H
Options : python christmas.py --message "Joyeux Noël Maman"
Quitter : touche Échap (ou fermer la fenêtre)
"""

import time
import tkinter as tk

from PIL import ImageTk

from elements import ELEMENTS
from monde import Monde
from moteur import Scene
from musique import Musique
from options import lire_options
from reglages import BG, COLS, FPS, ROWS, TAILLE_LETTRE
from rendu import Lettres
from souvenirs import Souvenirs


AIDE = """\
TIRER         tourner autour du sapin
MOLETTE       zoom
CLIC          ouvrir un cadeau

M  métamorphose             E  explosion
F  feux d'artifice          P  Père Noël
L  lumières                 N  neige, tempête
S  musique                  A  aurore boréale
V  message                  X  photo
G  GIF animé                F11  plein écran
H  cacher cette aide        Échap  quitter"""


class App:
    def __init__(self, options):
        self.root = tk.Tk()
        self.root.title("Christmas 2026 — H pour l'aide")
        self.root.configure(bg=BG)
        self.toile = tk.Label(self.root, bd=0, bg=BG)
        self.toile.pack(expand=True)
        self.plein_ecran = False
        # Les touches : chaque lettre lance une action
        self.touches = {"escape": self.root.destroy, "h": self.changer_aide, "f11": self.changer_ecran, "l": lambda: self.changer("Lumieres"),
                        "n": lambda: self.changer("Neige"),
                        "f": lambda: self.changer("Feux"),
                        "v": lambda: self.changer("Message"),
                        "m": lambda: self.changer("Sapin"),
                        "e": lambda: self.dire(self.element("Sapin").exploser(self.monde)),
                        "a": lambda: self.changer("Aurore"),
                        "s": lambda: self.dire(self.musique.suivante(self.monde.t)),
                        "x": lambda: self.dire(self.souvenirs.photo(self.image)),
                        "g": lambda: self.dire(self.souvenirs.filmer()),
                        "p": lambda: self.changer("PereNoel")}
        self.root.bind("<Key>", self.on_touche)
        self.aide = tk.Label(self.root, text=AIDE, justify="left", bg="#1a0d12", fg="#ffe9a8",
                             font=("Consolas", 11), padx=16, pady=12)
        self.depart = self.avant = (0, 0)
        self.monde = Monde()
        self.musique = Musique()
        self.souvenirs = Souvenirs()
        self.image = None         # la dernière image affichée
        self.scene = None
        self.construire(COLS, ROWS, TAILLE_LETTRE)
        self.elements = [Element(self.monde) for Element in ELEMENTS]
        # La souris : tirer = tourner, molette = zoomer
        self.toile.bind("<Button-1>", self.on_appui)
        self.toile.bind("<B1-Motion>", self.on_tirer)
        self.toile.bind("<ButtonRelease-1>", self.on_lacher)
        self.root.bind("<MouseWheel>", lambda e: self.scene.camera.zoomer(e.delta))
        self.root.bind("<Button-4>", lambda e: self.scene.camera.zoomer(1))       # Linux
        self.root.bind("<Button-5>", lambda e: self.scene.camera.zoomer(-1))
        if options.message.strip():
            self.element("Message").ecrire(options.message.upper().strip() + "  ")
        if options.vite:
            self.monde.debut -= 13
        self.tick()
        self.root.mainloop()
        self.musique.arreter()

    def construire(self, cols, rows, taille_lettre):
        """Prépare l'image pour une taille de fenêtre."""
        avant = self.scene
        self.scene = Scene(cols, rows)
        if avant:
            self.scene.camera = avant.camera
        self.lettres = Lettres(taille_lettre)
        self.taille = (cols * self.lettres.larg, rows * self.lettres.haut)
        self.photo = ImageTk.PhotoImage("RGB", self.taille)
        self.toile.configure(image=self.photo)

    def changer_ecran(self):
        self.plein_ecran = not self.plein_ecran
        self.root.attributes("-fullscreen", self.plein_ecran)
        if self.plein_ecran:
            # Des lettres plus grandes, juste assez pour remplir l'écran
            larg, haut = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            taille = max(8, round(TAILLE_LETTRE * haut / (ROWS * Lettres(TAILLE_LETTRE).haut)))
            essai = Lettres(taille)
            self.construire(-(-larg // essai.larg), -(-haut // essai.haut), taille)
        else:
            self.construire(COLS, ROWS, TAILLE_LETTRE)

    def changer_aide(self):
        if self.aide.winfo_ismapped():
            self.aide.place_forget()
        else:
            self.aide.place(x=16, y=16)

    def on_touche(self, event):
        action = self.touches.get(event.keysym.lower())
        if action:
            action()

    def element(self, nom):
        """Retrouve un élément par son nom."""
        return next(e for e in self.elements if type(e).__name__ == nom)

    def changer(self, nom):
        self.dire(self.element(nom).suivant(self.monde))

    def dire(self, texte):
        """Écrit un petit message dans le titre de la fenêtre."""
        self.root.title(f"Christmas 2026 — {texte}")

    def on_appui(self, event):
        self.scene.camera.tenue = True
        self.scene.camera.vitesse = 0
        self.depart = self.avant = (event.x, event.y)

    def on_tirer(self, event):
        self.scene.camera.glisser(event.x - self.avant[0], event.y - self.avant[1], self.monde.dt)
        self.avant = (event.x, event.y)

    def on_lacher(self, event):
        self.scene.camera.tenue = False
        # Un clic sans bouger : on essaie d'ouvrir un cadeau
        if abs(event.x - self.depart[0]) + abs(event.y - self.depart[1]) < 6:
            colonne, ligne = event.x / self.lettres.larg, event.y / self.lettres.haut
            if self.element("Cadeaux").clic(colonne, ligne, self.scene, self.monde):
                self.dire("SURPRISE !")

    def dessiner(self):
        self.scene.vider()
        a_plat = [e for e in self.elements if getattr(e, "APRES", False)]
        for element in self.elements:
            if element not in a_plat:
                element.dessiner(self.scene, self.monde)
        self.scene.finir()
        for element in a_plat:
            element.dessiner(self.scene, self.monde)

    def afficher(self):
        fond = self.scene.fond(self.taille)
        self.image = self.lettres.image(self.scene.chars, self.scene.color, fond)
        self.photo.paste(self.image)
        self.souvenirs.image(self.image)

    def tick(self):
        debut = time.perf_counter()
        self.monde.avancer()
        self.monde.note, self.monde.rythme = self.musique.rythme(self.monde.t)
        self.scene.camera.avancer(self.monde.dt)
        self.dessiner()
        self.afficher()
        passe = time.perf_counter() - debut
        self.root.after(max(1, round((1 / FPS - passe) * 1000)), self.tick)


if __name__ == "__main__":
    App(lire_options())
