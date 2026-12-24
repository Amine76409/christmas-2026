"""Une boîte à musique : deux chants de Noël joués avec des ondes.

Pas de fichier à télécharger. Les deux airs sont très anciens (1857 et 1818),
ils appartiennent à tout le monde.
"""

import tempfile
import wave
from pathlib import Path

import numpy as np

try:
    import winsound           # le son marche seulement sur Windows
except ImportError:
    winsound = None

HZ = 22050
NOTES = {"do": 60, "re": 62, "mi": 64, "fa": 65, "sol": 67, "la": 69, "si": 71}
ACCORDS = {"C": (48, 55, 64), "F": (41, 57, 60), "G": (43, 55, 59), "D": (50, 54, 57), "A": (45, 52, 60)}

# Une note = nom + durée en temps. + = plus aigu, - = plus grave
REFRAIN = "mi1 mi1 mi2 mi1 mi1 mi2 mi1 sol1 do1.5 re.5 mi4 fa1 fa1 fa1.5 fa.5 fa1 mi1 mi1 mi.5 mi.5 "
VIVE_LE_VENT = ("sol-1 mi1 re1 do1 sol-3 sol-.5 sol-.5 sol-1 mi1 re1 do1 la-4 la-1 fa1 mi1 re1 si-4 sol1 sol1 fa1 re1 mi4 "
                + REFRAIN + "mi1 re1 re1 mi1 re2 sol2 " + REFRAIN + "sol1 sol1 fa1 re1 do4")
DOUCE_NUIT = ("sol1.5 la.5 sol1 mi3 sol1.5 la.5 sol1 mi3 re+2 re+1 si3 do+2 do+1 sol3 "
              "la2 la1 do+1.5 si.5 la1 sol1.5 la.5 sol1 mi3 la2 la1 do+1.5 si.5 la1 sol1.5 la.5 sol1 mi3 "
              "re+2 re+1 fa+1.5 re+.5 si1 do+3 mi+3 do+1.5 sol.5 mi1 sol1.5 fa.5 re1 do6")
MORCEAUX = [  # nom, mélodie, accords, temps par accord, secondes par temps
    ("Vive le vent", VIVE_LE_VENT, "C C C F F G G C C C C C F C D G C C C C F C G C", 4, 0.30),
    ("Douce nuit", DOUCE_NUIT, "C C C C G G C C F F C C F F C C G G C C C G C C", 3, 0.42),
]


def lire(melodie):
    """Transforme le texte en liste de (note, durée)."""
    notes = []
    for mot in melodie.split():
        nom = mot.rstrip("0123456789.")
        hauteur = NOTES[nom.rstrip("+-")] + 12 * nom.count("+") - 12 * nom.count("-")
        notes.append((hauteur, float(mot[len(nom):])))
    return notes


def ajouter(piste, debut, note, duree, volume, timbre):
    """Ajoute une note. Ce qui dépasse la fin revient au début : la boucle est parfaite."""
    t = np.arange(int(duree * HZ)) / HZ
    f = 440 * 2 ** ((note - 69) / 12)
    son = sum(v * np.sin(2 * np.pi * f * k * t) for k, v in timbre) * np.exp(-t * 3.2) * np.minimum(1, t * 200)
    places = (int(debut * HZ) + np.arange(len(son))) % len(piste)
    piste[places] += son * volume


def composer(numero):
    """Renvoie (la piste, les moments où une note commence)."""
    _, melodie, accords, mesure, tempo = MORCEAUX[numero]
    notes, accords = lire(melodie), accords.split()
    piste = np.zeros(int(sum(d for _, d in notes) * tempo * HZ))
    debuts, temps = [], 0.0
    for note, duree in notes:
        debuts.append(temps * tempo)
        # Le son d'une boîte à musique : une note pure + des notes très aigües
        ajouter(piste, temps * tempo, note + 12, 1.8, 0.5, ((1, 1.0), (3, 0.35), (6.27, 0.12)))
        temps += duree
    for i, accord in enumerate(accords):
        for j in range(mesure):
            basse = ACCORDS[accord][0 if j == 0 else 1 + j % 2]
            ajouter(piste, (i * mesure + j) * tempo, basse, 1.2, 0.28, ((1, 1.0), (2, 0.4)))
            if numero == 0:                                   # les grelots
                bruit = np.random.default_rng(j).normal(0, 1, HZ // 12) * np.exp(-np.arange(HZ // 12) / 350)
                debut = int((i * mesure + j) * tempo * HZ)
                fin = min(len(piste), debut + len(bruit))
                piste[debut:fin] += np.diff(bruit, prepend=0)[: fin - debut] * 0.07
    return piste / np.abs(piste).max() * 0.8, np.array(debuts)


class Musique:
    def __init__(self):
        self.numero = -1          # -1 = silence
        self.debut = 0.0
        self.duree = 1.0
        self.debuts = np.zeros(1)

    def rythme(self, t):
        """Renvoie (numéro de la note, force) : 1 quand une note commence, puis ça baisse."""
        if self.numero < 0:
            return -1, 0.0
        place = (t - self.debut) % self.duree
        i = int(np.searchsorted(self.debuts, place, "right")) - 1
        return i, float(np.exp(-(place - self.debuts[i]) * 4))

    def suivante(self, t):
        """Morceau suivant, puis silence."""
        if winsound is None:
            return "la musique marche seulement sur Windows"
        self.numero += 1
        if self.numero >= len(MORCEAUX):
            self.arreter()
            return "musique coupée"
        piste, self.debuts = composer(self.numero)
        self.duree = len(piste) / HZ
        fichier = Path(tempfile.gettempdir()) / f"christmas_2026_{self.numero}.wav"
        winsound.PlaySound(None, winsound.SND_PURGE)
        with wave.open(str(fichier), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(HZ)
            f.writeframes((piste * 32767).astype("<i2").tobytes())
        winsound.PlaySound(str(fichier), winsound.SND_ASYNC | winsound.SND_LOOP | winsound.SND_FILENAME)
        self.debut = t
        return MORCEAUX[self.numero][0]

    def arreter(self):
        if self.numero >= 0 and winsound:
            winsound.PlaySound(None, winsound.SND_PURGE)
        self.numero = -1
