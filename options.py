"""Les options qu'on peut écrire après le nom du programme."""

import argparse
import unicodedata


def sans_accent(texte):
    """Les lettres du sapin n'ont pas d'accents : é devient e."""
    propre = unicodedata.normalize("NFD", texte)
    return "".join(c for c in propre if " " <= c <= "~")


def lire_options(arguments=None):
    p = argparse.ArgumentParser(description="Un sapin de Noël en ASCII 3D.")
    p.add_argument("--message", default="JOYEUX NOEL  2026", type=sans_accent,
                   help='le texte qui tourne, par exemple --message "Joyeux Noël Maman"')
    p.add_argument("--vite", action="store_true", help="affiche tout de suite le sapin entier")
    return p.parse_args(arguments)
