"""Ce que tous les éléments partagent : l'heure, le vent..."""

import time


class Monde:
    def __init__(self):
        self.debut = time.perf_counter()
        self.t = 0.0          # temps écoulé, en secondes
        self.forme = 0        # la forme du sapin (voir formes.py)
        self.eclat = 0.0      # 0 = décorations en place, 1 = envolées
        self.note, self.rythme = -1, 0.0     # la note jouée et sa force
        self.minuit = False   # devient True quand la fête commence
        self.neige = 1.0      # force de la neige (0 = il ne neige pas)
        self.dt = 0.0         # temps depuis l'image d'avant

    def avancer(self):
        """Suit la vraie horloge : même vitesse sur tous les PC."""
        t = time.perf_counter() - self.debut
        self.dt = min(t - self.t, 0.1)
        self.t = t
