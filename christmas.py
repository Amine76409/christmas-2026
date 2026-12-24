"""
Christmas 2026 : un sapin de Noël en ASCII art 3D qui tourne.

Le sapin pousse, puis la neige au sol, l'étoile, la guirlande,
les cadeaux et les boules apparaissent les uns après les autres.

Lancer :  python christmas.py
Quitter : touche Échap (ou fermer la fenêtre)
"""

import math
import tkinter as tk

import numpy as np

from objets import (build_balls, build_garland, build_gifts, build_ground, build_star,
                    build_tree, rng, tree_radius)
from reglages import *



TREE = build_tree()
GROUND = build_ground()
STAR = build_star()
GARLAND = build_garland()
GIFTS = build_gifts()
BALLS = build_balls()

# La neige qui tombe (en coordonnées écran)
SNOW = np.stack([rng.uniform(0, COLS, 250), rng.uniform(0, ROWS, 250),
                 rng.uniform(3, 9, 250)], axis=1)


# ---------------- Rendu 3D -> caractères ----------------

def project(pts, angle, spin=True):
    """Tourne les points autour de l'axe vertical et les projette sur l'écran."""
    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
    if spin:
        c, s = math.cos(angle), math.sin(angle)
        x, z = x * c - z * s, x * s + z * c
    # On regarde un peu d'en haut
    tilt = 0.45
    y2 = (y - 0.9) * math.cos(tilt) - z * math.sin(tilt)
    z2 = (y - 0.9) * math.sin(tilt) + z * math.cos(tilt)
    depth = z2 + 4.0
    f = 1.45 * ROWS / depth
    col = (COLS / 2 + x * f * 2).astype(int)     # *2 car un caractère est 2x plus haut
    row = (ROWS / 2 + 2 - y2 * f).astype(int)
    return col, row, depth, x, z


def light(x, z, y=None):
    """Éclairage simple : plus clair du côté de la lumière."""
    n = np.sqrt(x * x + z * z) + 1e-6
    return np.clip(0.65 + 0.4 * (x / n * 0.6 - z / n * 0.8), 0.35, 1.0)


def render(t):
    """Calcule une image au temps t : renvoie (caractères, couleurs)."""
    angle = t * SPIN
    layers = []   # liste de (col, row, profondeur, couleur, luminosité)

    # Le sapin pousse : on fait grandir les points de 0 à 1
    grow = np.clip((t - T_TREE) / 2.5, 0, 1)
    if grow > 0:
        scale = grow ** 0.7
        pts = TREE[0] * scale
        c, r, d, x, z = project(pts, angle)
        layers.append((c, r, d, TREE[1], light(x, z)))

    if t > T_GROUND:
        keep = rng.random(len(GROUND[0])) < np.clip((t - T_GROUND) / 1.0, 0, 1)
        c, r, d, x, z = project(GROUND[0][keep], angle)
        layers.append((c, r, d, GROUND[1][keep], np.full(len(c), 0.8)))

    if t > T_GARLAND:
        shown = GARLAND[2] < (t - T_GARLAND) / 2.0       # elle se déroule du haut vers le bas
        c, r, d, x, z = project(GARLAND[0][shown], angle)
        layers.append((c, r, d, GARLAND[1][shown], light(x, z)))

    if t > T_GIFTS:
        k = int(np.clip((t - T_GIFTS) / 1.2, 0, 1) * len(GIFTS[0]))
        c, r, d, x, z = project(GIFTS[0][:k], angle)
        layers.append((c, r, d, GIFTS[1][:k], light(x, z)))

    if t > T_BALLS:
        shown = BALLS[2] < (t - T_BALLS) * 12           # 12 boules par seconde
        c, r, d, x, z = project(BALLS[0][shown], angle)
        layers.append((c, r, d, BALLS[1][shown], light(x, z) * 1.1))

    if t > T_STAR:
        pulse = 0.85 + 0.15 * math.sin(t * 4)
        c, r, d, x, z = project(STAR[0], angle, spin=False)
        layers.append((c, r, d - 1, STAR[1], np.full(len(c), pulse)))

    chars = np.full((ROWS, COLS), " ")
    color = np.zeros((ROWS, COLS, 3))
    zbuf = np.full((ROWS, COLS), np.inf)

    if layers:
        c = np.concatenate([l[0] for l in layers])
        r = np.concatenate([l[1] for l in layers])
        d = np.concatenate([l[2] for l in layers])
        rgb = np.concatenate([l[3] for l in layers])
        lum = np.concatenate([l[4] for l in layers])
        ok = (c >= 0) & (c < COLS) & (r >= 0) & (r < ROWS)
        c, r, d, rgb, lum = c[ok], r[ok], d[ok], rgb[ok], lum[ok]
        # Z-buffer : on dessine du plus loin au plus proche, le plus proche gagne
        order = np.argsort(-d)
        c, r, d, rgb, lum = c[order], r[order], d[order], rgb[order], lum[order]
        zbuf[r, c] = d
        color[r, c] = rgb * lum[:, None]
        level = np.clip((lum * (len(SHADES) - 1)).astype(int), 1, len(SHADES) - 1)
        chars[r, c] = np.array(list(SHADES))[level]

    # La neige qui tombe (derrière le sapin seulement si la case est vide)
    SNOW[:, 1] += SNOW[:, 2] / FPS
    SNOW[:, 0] += np.sin(t + SNOW[:, 2]) * 0.1
    fallen = SNOW[:, 1] >= ROWS
    SNOW[fallen, 1] = 0
    SNOW[fallen, 0] = rng.uniform(0, COLS, fallen.sum())
    sc = SNOW[:, 0].astype(int) % COLS
    sr = SNOW[:, 1].astype(int)
    empty = chars[sr, sc] == " "
    chars[sr[empty], sc[empty]] = np.where(SNOW[empty, 2] > 6, "*", ".")
    color[sr[empty], sc[empty]] = (230, 235, 250)

    return chars, color


# ---------------- Fenêtre ----------------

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
        self.t = 0.0
        self.tick()
        self.root.mainloop()

    def tag_for(self, r, g, b):
        """Une couleur = un tag tkinter (créé une seule fois)."""
        name = "#%02x%02x%02x" % (r, g, b)
        if name not in self.tags:
            self.text.tag_configure(name, foreground=name)
            self.tags.add(name)
        return name

    def tick(self):
        chars, color = render(self.t)
        # On arrondit les couleurs pour ne pas créer des milliers de tags
        q = (np.clip(color, 0, 255) // 20 * 20 + 10).clip(0, 255).astype(int)

        # On regroupe les caractères qui ont la même couleur (plus rapide)
        args = []
        for row in range(ROWS):
            run, run_tag = "", None
            for col in range(COLS):
                tag = self.tag_for(*q[row, col])
                if tag != run_tag and run:
                    args += [run, run_tag]
                    run = ""
                run_tag = tag
                run += chars[row, col]
            args += [run + "\n", run_tag]

        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", *args)
        self.text.config(state="disabled")

        self.t += 1 / FPS
        self.root.after(int(1000 / FPS), self.tick)


if __name__ == "__main__":
    App()
