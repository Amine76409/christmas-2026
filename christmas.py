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
