# Pokémon Version Blanche 2 (FR)

- **ROM attendue** : `Pokemon - Version Blanche 2 (France) (NDSi Enhanced).nds` (code jeu IRDF), ou sa version allégée `..._trim.nds`.
- **Script** : `apply_patch_blanche2.py` (à mettre dans le même dossier que la ROM).
- **ROM créée** : `Blanche2_<graine>_....nds`
- **Commande recommandée** : `python apply_patch_blanche2.py --shiny 1/256 --legendaires`

Mêmes options que Noire 2 : `--shiny`, `--seed`, `--legendaires`, `--difficulte`, `--vitesse`, `--texte`, `--complet`.

Exemple (facile, shiny 1/4, légendaires, vitesse max) :

```
python apply_patch_blanche2.py --shiny 1/4 --legendaires --difficulte facile --vitesse 4
```

Toutes les options et le tutoriel complet sont dans le [README principal](../../README.md).
