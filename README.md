# Christmas 2026 🎄

Un Noël entier en ASCII art 3D : sapin, train, bonhomme de neige, Père Noël, feux d'artifice et musique. **Tire avec la souris pour tourner autour.**

## Lancer

Double-clique sur **`lancer.bat`**, ou :

```bash
python -m pip install -r requirements.txt
python christmas.py
```

Avec ton propre message autour du sapin :

```bash
python christmas.py --message "Joyeux Noël Maman"
```

`--vite` affiche tout de suite le sapin entier.

## Ce qu'on peut faire

| Action | Effet |
|---|---|
| Tirer avec la souris / molette | tourner autour du sapin / zoomer |
| Clic sur un cadeau | il explose en confettis |
| **M** | métamorphose : cœur, flocon, 2026, galaxie |
| **E** | le sapin explose, puis se reconstruit |
| **F** | feux d'artifice |
| **P** | le Père Noël passe avec ses rennes |
| **S** | *Vive le vent*, puis *Douce nuit* (Windows) : tout danse en rythme |
| **L** / **N** | 4 modes de lumières / neige, tempête |
| **A** / **V** | aurore boréale / message |
| **X** / **G** | photo PNG / GIF animé, dans le dossier `souvenirs` |
| **F11** / **H** / **Échap** | plein écran / aide / quitter |

En haut, le compte à rebours avant Noël ou la nouvelle année. **À minuit pile, le grand feu d'artifice part tout seul.**

## Comment ça marche

- Chaque objet est un nuage de **points 3D**. On les fait **tourner**, puis on les **projette** sur la grille (`moteur.py`).
- Les points sont dessinés du plus loin au plus proche : **le plus proche gagne**.
- Chaque point sait vers où il regarde, donc il est plus clair **du côté de la lumière**.
- Le **halo** des ampoules est une petite image floue placée derrière les lettres.
- La **métamorphose** (`formes.py`) : chaque forme a le même nombre de points, chacun voyage vers sa nouvelle place.
- La **musique** (`musique.py`) est calculée note par note avec des ondes.
- Chaque élément a son fichier dans `elements/`. Pour en ajouter un, on crée une classe et on l'ajoute dans `elements/__init__.py`.

## Tests et vitesse

```bash
python -m unittest
python mesure.py
```
