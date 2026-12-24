"""Garde un souvenir : une photo (PNG) ou une animation (GIF)."""

import threading
from datetime import datetime
from pathlib import Path

DOSSIER = Path(__file__).parent / "souvenirs"
IMAGES_GIF = 40


def nouveau_nom(extension):
    DOSSIER.mkdir(exist_ok=True)
    return DOSSIER / f"{datetime.now():%Y-%m-%d_%H-%M-%S}.{extension}"


class Souvenirs:
    def __init__(self):
        self.film = None          # les images du GIF en cours, ou None
        self.compte = 0

    def photo(self, image):
        nom = nouveau_nom("png")
        image.save(nom)
        return f"photo gardée : {nom.name}"

    def filmer(self):
        if self.film is None:
            self.film = []
        return "GIF en cours..."

    def image(self, image):
        """Appelé à chaque image. On en garde une sur trois."""
        if self.film is None:
            return
        self.compte += 1
        if self.compte % 3 == 0:
            # Toutes les images d'un GIF doivent avoir la même taille
            taille = self.film[0].size if self.film else (image.width // 2, image.height // 2)
            self.film.append(image.resize(taille))
        if len(self.film) >= IMAGES_GIF:
            film, self.film = self.film, None
            # L'écriture est lente : on la fait à côté, sans bloquer l'animation
            threading.Thread(target=self.ecrire, args=(film,)).start()

    def ecrire(self, film):
        petites = [i.quantize(96) for i in film]
        petites[0].save(nouveau_nom("gif"), save_all=True, append_images=petites[1:], duration=100, loop=0)
