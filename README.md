# UNIVERSAL_LOG — Collatz, continuation v7.14–v7.20
Extension modulaire indépendante du moteur universel v7.13, dont une copie intacte est dans `legacy/`. L'archive originale n'a pas été modifiée; son SHA256 est fourni. Chaque étape a un commit/tag local. Aucune revendication de résolution de Collatz, d'originalité bibliographique ou de preuve formelle compilée.

## Exécution (depuis la racine)
Python 3.13 recommandé. Le noyau exact est standard-library uniquement. Les tests utilisent également les artefacts enregistrés.

```
python -m unittest discover -s tests -v
python -m collatz.reproduce_exact
python -m collatz.v720
```

Pour relancer le pilote statistique (plus lent):

```
python -m pip install -r requirements-statistics.txt
python -m collatz.v718
```

`COLLATZ_WORKERS` permet de limiter les processus. Les versions exactes produisent des JSON déterministes; les décimales de présentation utilisent les flottants Python. Le pilote statistique dépend des versions de NumPy/SciPy/BLAS et de l'environnement, et n'est pas garanti bit-à-bit sur toutes les architectures. `results/v718_run.log` conserve les avertissements du run. `formal/` contient un brouillon Lean non compilé, voir note v7.19. Le workflow GitHub teste les artefacts et les régénérations exactes; il n'a pas encore été exécuté sur GitHub.

## Versions
- v7.14: certificat rationnel, coquilles j>=16.
- v7.15: DP exact et obstruction par rotation cyclique.
- v7.16: solveur de cylindres/contraintes, vérification brute de 4 coquilles.
- v7.17: 53 cas adversariaux, cap explicite.
- v7.18: pilote des 29 emplacements d'estimateurs et 4 diagnostics, MC 50; DANCo non implémenté.
- v7.19: brouillon de formalisation Lean (non compilé).
- v7.20: exclusion finie de tous les impairs 3<=n<2^25 par première descente; pas de résultat universel.

Les fichiers `notes/` distinguent les démonstrations, les expériences, les limites et les non-revendications.

## Publication Git
La création de la branche distante `research/collatz-v7.14-v7.17-20261129` dans `FindPrint/universal-log-research` a renvoyé HTTP 403 de l'intégration. Aucun fichier distant modifié. L'historique est autonome: le bundle peut être cloné puis poussé vers une **nouvelle branche** ou un nouveau dépôt. Ne pas fusionner automatiquement l'historique autonome à main.
