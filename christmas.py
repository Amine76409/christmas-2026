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

# ---------------- Réglages ----------------
COLS, ROWS = 160, 60      # taille de l'image en caractères
FPS = 20                  # images par seconde
SPIN = 0.5                # vitesse de rotation (radians par seconde)
FONT = ("Consolas", 8)
BG = "#03040a"

# Quand chaque élément apparaît (en secondes)
T_TREE = 0.0      # le sapin commence à pousser
T_GROUND = 2.0    # la neige au sol
T_STAR = 3.5      # l'étoile
T_GARLAND = 4.5   # la guirlande
T_GIFTS = 6.5     # les cadeaux
T_BALLS = 8.0     # les boules

SHADES = " .:-=+*#%@"     # du plus sombre au plus clair
rng = np.random.default_rng(2026)


# ---------------- Construction de la scène ----------------
# Chaque objet = une liste de points 3D (x, y, z) + une couleur par point.
# y est la hauteur (0 = le sol).

def tree_radius(y):
    """Rayon du sapin à la hauteur y (avec des 'étages' de branches)."""
    h = (y - 0.15) / 1.55                       # 0 en bas, 1 en haut
    tiers = (h * 6) % 1                         # 6 étages
    return 0.85 * (1 - h) * (0.75 + 0.25 * tiers)


def build_tree(n=9000):
    y = rng.uniform(0.15, 1.70, n)
    a = rng.uniform(0, 2 * math.pi, n)
    r = tree_radius(y) * np.sqrt(rng.uniform(0.6, 1.0, n))   # surtout en surface
    pts = np.stack([r * np.cos(a), y, r * np.sin(a)], axis=1)
    green = rng.uniform(0.6, 1.0, n)[:, None]
    col = np.array([40, 190, 70]) * green + np.array([10, 10, 10])
    # Le tronc
    m = 600
    ty = rng.uniform(0.0, 0.2, m)
    ta = rng.uniform(0, 2 * math.pi, m)
    trunk = np.stack([0.08 * np.cos(ta), ty, 0.08 * np.sin(ta)], axis=1)
    tcol = np.tile([110, 70, 40], (m, 1))
    return np.vstack([pts, trunk]), np.vstack([col, tcol])


def build_ground(n=3500):
    a = rng.uniform(0, 2 * math.pi, n)
    r = 1.2 * np.sqrt(rng.uniform(0, 1, n))
    pts = np.stack([r * np.cos(a), np.zeros(n), r * np.sin(a)], axis=1)
    col = np.tile([200, 210, 225], (n, 1)) * rng.uniform(0.7, 1.0, n)[:, None]
    return pts, col


def build_star(n=500):
    """Étoile à 5 branches (toujours face à nous)."""
    a = rng.uniform(0, 2 * math.pi, n)
    branch = np.abs(np.cos(a * 5 / 2))            # 1 sur les pointes
    r = rng.uniform(0, 1, n) * (0.06 + 0.10 * branch ** 3)
    pts = np.stack([r * np.sin(a), 1.80 + r * np.cos(a), np.zeros(n)], axis=1)
    col = np.tile([255, 210, 60], (n, 1))
    return pts, col


def build_garland(n=2500):
    """Une spirale rouge qui descend autour du sapin."""
    s = np.linspace(0, 1, n)                      # 0 = en haut, 1 = en bas
    y = 1.60 - s * 1.35
    a = s * 5 * 2 * math.pi
    r = tree_radius(y) + 0.03
    pts = np.stack([r * np.cos(a), y, r * np.sin(a)], axis=1)
    col = np.tile([220, 30, 40], (n, 1))
    return pts, col, s


def build_gifts():
    """Des cadeaux (cubes) autour du pied du sapin."""
    colors = [(200, 30, 40), (40, 80, 200), (120, 50, 180), (30, 140, 90), (210, 160, 40)]
    pts, col = [], []
    for i, color in enumerate(colors):
        a = i * 2 * math.pi / len(colors) + 0.4
        cx, cz = 0.95 * math.cos(a), 0.95 * math.sin(a)
        size = rng.uniform(0.12, 0.18)
        p = rng.uniform(-1, 1, (700, 3))
        face = rng.integers(0, 3, 700)            # on met chaque point sur une face
        p[np.arange(700), face] = np.sign(p[np.arange(700), face])
        ribbon = (np.abs(p[:, 0]) < 0.15) | (np.abs(p[:, 2]) < 0.15)
        c = np.where(ribbon[:, None], np.array([240, 220, 120]), np.array(color))
        p = p * size + np.array([cx, size, cz])
        pts.append(p)
        col.append(c)
    return np.vstack(pts), np.vstack(col)


def build_balls(count=45, per_ball=60):
    """Des boules de couleur sur les branches. Renvoie aussi le numéro de chaque boule."""
    colors = [(230, 40, 50), (50, 110, 230), (240, 190, 50), (230, 100, 180), (200, 200, 210)]
    pts, col, ids = [], [], []
    for i in range(count):
        y = rng.uniform(0.25, 1.55)
        a = rng.uniform(0, 2 * math.pi)
        r = tree_radius(y) + 0.02
        center = np.array([r * math.cos(a), y, r * math.sin(a)])
        d = rng.normal(size=(per_ball, 3))
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
        pts.append(center + d * 0.055)
        col.append(np.tile(colors[i % len(colors)], (per_ball, 1)))
        ids.append(np.full(per_ball, i))
    return np.vstack(pts), np.vstack(col), np.concatenate(ids)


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
