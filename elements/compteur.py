"""Le compte à rebours : Noël d'abord, puis la nouvelle année."""

from datetime import datetime

NOEL, NOUVEL_AN = "NOEL", "LA NOUVELLE ANNEE"


def prochaine_fete(maintenant):
    """Renvoie (nom, secondes qui restent, True si c'est la fête aujourd'hui)."""
    annee = maintenant.year
    if (maintenant.month, maintenant.day) == (12, 25):
        return NOEL, 0, True
    if (maintenant.month, maintenant.day) == (1, 1):
        return NOUVEL_AN, 0, True
    noel = datetime(annee, 12, 25)
    if maintenant < noel:
        return NOEL, (noel - maintenant).total_seconds(), False
    return NOUVEL_AN, (datetime(annee + 1, 1, 1) - maintenant).total_seconds(), False


def ecrire(maintenant):
    nom, reste, fete = prochaine_fete(maintenant)
    if fete:
        return "*  JOYEUX NOEL !  *" if nom == NOEL else f"*  BONNE ANNEE {maintenant.year} !  *"
    reste = int(reste)
    jours, h, m, s = reste // 86400, reste // 3600 % 24, reste // 60 % 60, reste % 60
    texte = f"{jours} j " if jours else ""
    return f"{nom} DANS {texte}{h:02} h {m:02} min {s:02} s"


class Compteur:
    APRES = True

    def __init__(self, monde):
        self.fete = prochaine_fete(datetime.now())[2]

    def dessiner(self, scene, monde):
        maintenant = datetime.now()
        fete = prochaine_fete(maintenant)[2]
        if fete and not self.fete:
            monde.minuit = True              # c'est l'heure : que la fête commence !
        self.fete = fete
        texte = ecrire(maintenant)
        scene.texte((scene.cols - len(texte)) // 2, 1, texte, (255, 225, 140), devant=True)
