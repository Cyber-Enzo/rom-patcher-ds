# ROM Patcher DS

Scripts Python pour personnaliser des jeux Nintendo DS : Pokémon sauvages aléatoires, taux de shiny réglable, difficulté des dresseurs, etc.

**Aucune ROM n'est fournie en bas de la page.** Chaque script modifie une copie de **ta propre ROM** (dump de ta cartouche). Ta ROM d'origine n'est jamais modifiée : le script crée un nouveau fichier `.nds` à côté.

## Jeux disponibles

| Jeu | Dossier | Statut |
|---|---|---|
| Pokémon Version Noire 2 (FR, NDSi Enhanced, code IREF) | [`jeux/pokemon-noire-2`](jeux/pokemon-noire-2) | Testé sur melonDS et 2DS XL (TWiLight Menu++) |
| Pokémon Version Blanche 2 (FR, NDSi Enhanced, code IRDF) | [`jeux/pokemon-blanche-2`](jeux/pokemon-blanche-2) | Vérifié, à tester en jeu |
| Pokémon Version Or HeartGold (FR, code IPKF) | [`jeux/pokemon-heartgold`](jeux/pokemon-heartgold) | Testé sur melonDS et DSi (TWiLight Menu++) |

D'autres jeux seront ajoutés plus tard, chacun dans son dossier sous `jeux/`.

## Prérequis

1. **Python 3** (3.8 ou plus récent) : https://www.python.org/downloads/ ; sous Windows, coche « Add Python to PATH » pendant l'installation.
2. **Ta ROM** du jeu, avec exactement le nom indiqué plus bas.
3. Aucune autre bibliothèque n'est nécessaire.

## Utilisation (exemple : Pokémon Noire 2)

1. Télécharge le script du jeu : `jeux/pokemon-noire-2/apply_patch_v4.py`.
2. Mets-le dans le **même dossier** que ta ROM, par exemple `C:\Users\toi\Documents\ROMS`.
3. La ROM doit s'appeler `Pokemon - Version Noire 2 (France) (NDSi Enhanced).nds` (ou la version allégée `..._trim.nds`).
4. Ouvre un terminal dans ce dossier (dans l'Explorateur Windows : clic dans la barre d'adresse, tape `cmd`, Entrée).
5. Lance une commande, par exemple :

```
python apply_patch_v4.py --shiny 1/256 --legendaires
```

6. Le script affiche le nom de la nouvelle ROM, par exemple `Noire2_a1b2c3_shiny-1sur256_legendaires.nds`. Copie-la sur ta carte SD ou ouvre-la dans ton émulateur.

Chaque lancement tire une nouvelle graine : deux joueurs qui lancent la même commande ont des Pokémon différents. Pour refaire exactement la même ROM, réutilise la graine affichée avec `--seed`.

### Pokémon Blanche 2

Même fonctionnement, avec le script `jeux/pokemon-blanche-2/apply_patch_blanche2.py` et la ROM `Pokemon - Version Blanche 2 (France) (NDSi Enhanced).nds` (ou `..._trim.nds`). La ROM créée s'appelle `Blanche2_<graine>_....nds`. Toutes les options ci-dessous fonctionnent pareil : remplace simplement `apply_patch_v4.py` par `apply_patch_blanche2.py` dans les commandes.

```
python apply_patch_blanche2.py --shiny 1/256 --legendaires
```

## Options (Noire 2 et Blanche 2)

| Option | Valeurs | Effet | Statut |
|---|---|---|---|
| `--shiny` | `1/8192` (normal), `1/256`, `1/64`, `1/16`, `1/4`, `tous` | Taux de shiny pour tous les Pokémon, y compris starters, légendaires et Pokémon donnés | Testé |
| `--seed` | n'importe quel texte | Graine du hasard ; sans cette option, une graine aléatoire est tirée | Testé |
| `--legendaires` | (aucune valeur) | Autorise les légendaires et fabuleux dans les rencontres sauvages | Testé |
| `--difficulte` | `facile` (x0,75), `moyen` (normal), `difficile` (x1,25), ou un pourcentage comme `150` | Niveau des Pokémon des dresseurs (borné entre 1 et 100) | Vérifié, à tester en jeu |
| `--vitesse` | `1` (normal), `2`, `4` | Déplacements dans le monde 2x ou 4x plus rapides | Expérimental |
| `--texte` | `normal`, `appui` | Avec `appui`, A ou B affiche tout le texte d'un coup | Expérimental |
| `--complet` | (aucune valeur) | Garde la taille complète de la ROM source | Rarement utile |

Les rencontres sauvages (herbe, eau, grottes, etc.) sont toujours randomisées. Les starters et les légendaires fixes ne changent pas d'espèce.

### Exemples de commandes

Partie recommandée (uniquement des options testées) :

```
python apply_patch_v4.py --shiny 1/256 --legendaires
```

Partie difficile :

```
python apply_patch_v4.py --shiny 1/256 --legendaires --difficulte difficile
```

Tout activer (options expérimentales comprises) :

```
python apply_patch_v4.py --shiny 1/256 --legendaires --difficulte difficile --vitesse 4 --texte appui
```

Test rapide des shiny (1 chance sur 4) :

```
python apply_patch_v4.py --shiny 1/4
```

Aide intégrée :

```
python apply_patch_v4.py --help
```

## Jouer sur 2DS / 3DS (TWiLight Menu++)

1. Copie la ROM générée sur la carte SD, dans le dossier de tes jeux DS.
2. Dans TWiLight Menu++, place le curseur sur le jeu et appuie sur **Y** pour ses réglages.
3. Réglages conseillés : **Lancer en : Mode DSi**, **Vitesse CPU ARM9 : 133 MHz (TWL)**, **Lecture DMA carte : Activé**.
4. Lance le jeu. Pour un soft reset : **L + R + Start + Select**.

## En cas de problème

- « ROM introuvable » : la ROM n'est pas dans le même dossier que le script, ou son nom est différent.
- Le jeu plante avec une option expérimentale : régénère la ROM sans cette option. Les options sont indépendantes.
- Garde une copie de ton fichier `.sav` avant de passer d'une ROM à une autre.


## Télécharger les fichiers .nds

1. Se rendre sur ce site : [Décoder du Base64 pour retrouver le texte ou le lien](https://www.base64decode.org).
2. Coller dans la zone de texte ce hash : `aHR0cHM6Ly93d3cuamV1eG1hbmdhcy5jb20vcm9tcy1ldC1pc29zL25kcy8`.
3. Récupérer le lien du site.
4. Choisir et télécharger la ROM que vous souhaitez.
