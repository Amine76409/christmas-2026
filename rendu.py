"""Transforme les lettres et les couleurs en vraie image.

Astuce : la forme de chaque lettre est dessinée une seule fois, au démarrage.
Ensuite, une image = des morceaux tout prêts recopiés au bon endroit.
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# On prend la première police trouvée (Windows, puis Linux, puis Mac)
POLICES = ["consolab.ttf", "consola.ttf", "DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"]


def charger_police(taille):
    for nom in POLICES:
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            continue
    return ImageFont.load_default(taille)


def code(lettre):
    """Le numéro d'une lettre (l'espace = 0)."""
    return ord(lettre) - 32


class Lettres:
    """La forme de toutes les lettres du clavier."""

    def __init__(self, taille):
        police = charger_police(taille)
        haut, bas = police.getmetrics()
        self.larg = max(1, round(police.getlength("@")))
        self.haut = haut + bas
        formes = []
        for i in range(95):
            img = Image.new("L", (self.larg, self.haut))
            ImageDraw.Draw(img).text((0, 0), chr(32 + i), fill=255, font=police)
            formes.append(np.asarray(img))
        # Une ligne de pixels d'une lettre = un seul gros élément à recopier
        formes = np.ascontiguousarray(np.stack(formes).reshape(-1, self.larg))
        self.morceaux = formes.view(f"V{self.larg}").ravel()
        self.numeros = np.arange(self.haut, dtype=np.int32)[None, :, None]

    def image(self, chars, color, fond):
        """chars = numéros des lettres, color = couleurs, fond = image ou couleur derrière."""
        rows, cols = chars.shape
        taille = (cols * self.larg, rows * self.haut)
        places = chars[:, None, :].astype(np.int32) * self.haut + self.numeros
        pixels = np.take(self.morceaux, places)
        masque = Image.frombuffer("L", taille, pixels.tobytes(), "raw", "L", 0, 1)
        petites = Image.fromarray(np.clip(color, 0, 255).astype(np.uint8))
        couleurs = petites.resize(taille, Image.NEAREST)
        if isinstance(fond, str):
            fond = Image.new("RGB", taille, fond)
        return Image.composite(couleurs, fond, masque)
