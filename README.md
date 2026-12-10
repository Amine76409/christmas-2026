# Christmas 2026 🎄

Un sapin de Noël en ASCII art 3D qui tourne, en Python.

Le sapin pousse, puis la neige au sol, l'étoile, la guirlande, les cadeaux et les boules apparaissent les uns après les autres, pendant que la neige tombe.

## Lancer

```bash
python -m pip install -r requirements.txt
python christmas.py
```

Touche **Échap** pour quitter.

## Comment ça marche

- Chaque objet (sapin, sol, étoile, guirlande, cadeaux, boules) est un nuage de **points 3D**.
- À chaque image, on fait **tourner** les points autour de l'axe vertical, puis on les **projette** sur une grille de caractères.
- Un **z-buffer** garde le point le plus proche dans chaque case.
- La luminosité choisit le caractère (` .:-=+*#%@`) et la couleur vient de l'objet.
- L'affichage se fait dans une fenêtre `tkinter`.

Tu peux changer les réglages en haut de `christmas.py` (`SPIN`, `FPS`, `COLS`, `ROWS`, les temps d'apparition…).
