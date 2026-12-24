"""
Christmas 2026 : un sapin de Noël en ASCII art 3D qui tourne.

Le sapin pousse, puis la neige au sol, l'étoile, la guirlande,
les cadeaux et les boules apparaissent les uns après les autres.

Lancer :  python christmas.py
Quitter : touche Échap (ou fermer la fenêtre)
"""

import tkinter as tk

import numpy as np

from elements import ELEMENTS
from monde import Monde
from moteur import Scene
from reglages import BG, COLS, FONT, FPS, ROWS, SPIN


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Christmas Tree 2026")
        self.root.configure(bg=BG)
        self.text = tk.Text(self.root, width=COLS, height=ROWS, bg=BG,
                            font=FONT, bd=0, highlightthickness=0, wrap="none")
        self.text.pack(padx=10, pady=10)
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.tags = set()
        self.monde = Monde()
        self.scene = Scene(COLS, ROWS)
        self.elements = [Element(self.monde) for Element in ELEMENTS]
        self.tick()
        self.root.mainloop()

    def tag_for(self, r, g, b):
        """Une couleur = un tag tkinter (créé une seule fois)."""
        name = "#%02x%02x%02x" % (r, g, b)
        if name not in self.tags:
            self.text.tag_configure(name, foreground=name)
            self.tags.add(name)
        return name

    def dessiner(self):
        self.scene.vider()
        for element in self.elements[:-1]:
            element.dessiner(self.scene, self.monde)
        self.scene.finir()
        self.elements[-1].dessiner(self.scene, self.monde)      # la neige, à plat

    def afficher(self):
        lettres = np.array([chr(32 + i) for i in range(95)])[self.scene.chars]
        # On arrondit les couleurs pour ne pas créer des milliers de tags
        q = (np.clip(self.scene.color, 0, 255) // 20 * 20 + 10).clip(0, 255).astype(int)
        args = []
        for row in range(ROWS):
            run, run_tag = "", None
            for col in range(COLS):
                tag = self.tag_for(*q[row, col])
                if tag != run_tag and run:
                    args += [run, run_tag]
                    run = ""
                run_tag = tag
                run += lettres[row, col]
            args += [run + "\n", run_tag]
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", *args)
        self.text.config(state="disabled")

    def tick(self):
        self.scene.camera.angle = self.monde.t * SPIN
        self.dessiner()
        self.afficher()
        self.monde.t += 1 / FPS
        self.monde.dt = 1 / FPS
        self.root.after(int(1000 / FPS), self.tick)


if __name__ == "__main__":
    App()
