# Pokémon Version Or HeartGold (FR)

- **ROM attendue :** `Pokemon - Version Or HeartGold (France).nds` (code jeu `IPKF`, 134 217 728 octets). Le script refuse toute autre ROM.
- **Script :** `apply_patch_heartgold.py`, à mettre dans le même dossier que la ROM.
- **ROM créée :** `HeartGold_<graine>_....nds`. Ta ROM d'origine n'est jamais modifiée.
- **Testé** sur melonDS et sur Nintendo DSi avec TWiLight Menu++.

**Commande recommandée** (shiny 1/32, légendaires possibles, difficile, vitesse x2, texte rapide) :

```
python apply_patch_heartgold.py --shiny 1/32 --legendaires --difficulte difficile --vitesse 2
```

Le texte rapide est activé par défaut. Il n'y a rien à ajouter pour l'avoir.

## Ce que fait le script

- **Pokémon sauvages aléatoires partout :**
  - herbes hautes (matin, jour et nuit) et vagues (swarms) ;
  - surf, les 3 cannes à pêche et Éclate-Roc ;
  - radio Hoenn/Sinnoh, arbres (Coup d'Boule) et Concours de Capture.

  Les starters, les Pokémon fixes, les cadeaux et les Pokémon errants gardent leur espèce.
- **Dresseurs aléatoires :** chaque Pokémon de dresseur est tiré au hasard. Le niveau peut être ajusté avec la difficulté.
- **Taux de shiny réglable,** starters et légendaires compris. Les blocages anti-shiny du jeu sont retirés.
- **Shinies personnalisés,** en combat ET sur le Pokémon qui te suit :

  | Pokémon | Shiny |
  |---|---|
  | Germignon, Macronium, Méganium | Néon électrique (rose et cyan) |
  | Héricendre, Feurisson, Typhlosion | Nébuleuse (corps noir, flammes cyan, violet et magenta) |
  | Kaiminus, Crocrodil, Aligatueur | Soleil couchant (orange et indigo) |
  | Lugia | Abysse (bleu nuit et or) |
  | Ho-Oh | Phénix de glace (bleu glacier) |
- **Vitesse x2 ou x4 :** marche et course accélérées. Le Pokémon qui te suit va à la même vitesse, et l'animation des jambes suit le nouveau rythme.
- **Texte rapide :** pendant qu'un texte s'écrit, un appui sur A ou B affiche le reste de la boîte d'un coup. L'appui suivant passe à la suite.

## Options

| Option | Valeurs | Défaut | Effet |
|---|---|---|---|
| `--shiny` | `1/8192`, `1/256`, `1/64`, `1/32`, `1/16`, `1/4`, `tous` | `1/32` | Chance d'être shiny. `1/8192` = jeu d'origine. |
| `--palettes` | `perso`, `normal` | `perso` | `normal` garde les shinies d'origine du jeu. |
| `--legendaires` | (aucune valeur) | désactivé | Légendaires et fabuleux possibles chez les sauvages et les dresseurs. |
| `--dresseurs` | `aleatoire`, `normal` | `aleatoire` | `normal` garde les équipes d'origine. |
| `--difficulte` | `facile`, `moyen`, `difficile`, ou un pourcentage (10 à 300) | `moyen` | Niveaux des dresseurs : x0.75, x1, x1.25, ou le pourcentage choisi (ex. `150`). |
| `--vitesse` | `1`, `2`, `4` | `1` | Vitesse de déplacement. |
| `--texte` | `appui`, `normal` | `appui` | `normal` = défilement du texte d'origine. |
| `--seed` | n'importe quel texte | aléatoire | Graine. La même graine redonne exactement la même ROM. |

Exemples :

```
python apply_patch_heartgold.py --shiny 1/4 --legendaires --difficulte facile --vitesse 4
python apply_patch_heartgold.py --shiny 1/8192 --palettes normal --dresseurs normal --texte normal
python apply_patch_heartgold.py --seed 3de29c --shiny 1/32 --legendaires --difficulte 150 --vitesse 2
```

## Jouer sur DSi (TWiLight Menu++)

1. Copie la ROM créée sur la carte SD, par exemple dans `sd:/roms/nds/`.
2. Lance-la depuis TWiLight Menu++.
3. La sauvegarde (`.sav`) porte le même nom que la ROM. Si tu régénères une ROM pour une partie déjà commencée :
   - utilise la même graine (`--seed`) et les mêmes options, pour que la ROM ait le même nom ;
   - sinon, renomme ton `.sav` avec le nom de la nouvelle ROM.

Pour tester rapidement les shinies : génère une ROM avec `--shiny 1/4`, puis fais un soft reset (**L + R + Start + Select**) au choix du starter.

## Aperçu des shinies (facultatif)

`apercu_shiny.py` crée une image PNG avec 3 colonnes : sprite normal, shiny d'origine et shiny personnalisé. Il ne modifie rien. Mets-le dans le même dossier que la ROM et le script, puis lance :

```
python apercu_shiny.py 152 155 158 249 250
```

## Limites connues

- Le Parc Safari n'est pas randomisé.
- En vitesse x4, la course est limitée à la même vitesse qu'en x2.

Le tutoriel général (installer Python, ouvrir un terminal) est dans le [README principal](../../README.md).
