# UNIVERSAL_LOG — Collatz, continuation v7.14–v7.23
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

## Continuation v7.21–v7.23
- v7.21 : deux modèles nuls arithmétiques; 8192 préfixes de 128 valuations; graines et mots bruts.
- v7.22 : composition exacte, 2000 contrôles et 800 énumérations finies; obstruction des cylindres imbriqués.
- v7.23 : borne entière sur le minimum des cycles de longueur donnée, conditionnée au certificat v7.20; 512 longueurs accélérées exclues pour les cycles non triviaux. Critère de stabilisation des résidus.

```sh
python -m collatz.v721
python -m collatz.v722
python -m collatz.v723
python -m unittest discover -s tests -v
```

Les nouveaux artefacts sont déterministes dans l'environnement testé; les fichiers JSON de probabilités contiennent des approximations d'affichage. Les tests vérifient indépendamment les 8192 mots de valuations. Le modèle nul arithmétique n'est pas encore intégré aux 29 estimateurs et aux quatre diagnostics; DANCo et Lean restent à terminer.

## Nouveau dépôt dédié
Nom proposé : `FindPrint/universal-log-collatz`. Nouvelle tentative de création de branche sur le dépôt existant : HTTP 403. L'intégration ne propose pas la création de dépôts. Aucun dépôt distant n'a été créé. Pour publier, créer un dépôt vide (sans README, licence ni .gitignore initial) sur https://github.com/new puis cloner le bundle et pousser tous les tags :

```powershell
git clone UNIVERSAL_LOG_COLLATZ_v7.14-v7.23.git.bundle universal-log-collatz
cd universal-log-collatz
git branch -M main
git remote set-url origin https://github.com/FindPrint/universal-log-collatz.git
git push -u origin main --tags
```

## Continuation v7.24–v7.40
See `notes/v724_726.md`, `notes/v727_730.md`, `notes/v731_740.md`. The actual remote is https://github.com/FindPrint/FindPrint-universal-log-collatz (initialized separately; remote history is not the complete local history). Do not force-push or overwrite it.

```sh
python -m collatz.v731_735
python -m collatz.v738_739
python -m unittest discover -s tests -v
python -m collatz.v736 --paths 24 --workers 4
# Optional, real DANCo dependency must be installed and benchmarked first:
python -m pip install -r requirements-danco.txt
python -m collatz.v740_danco
python -m collatz.v736_danco --paths 24 --workers 2 --danco
```

DANCo is not yet validated with the actual backend. Lean drafts remain uncompiled. The statistical runs are descriptive and use paired perturbations; no universal proof. Raw v7.36 results are in `results/v736.jsonl`.

## v7.44–v7.49 — estimator audit and canonical lifting
See `notes/v744_749.md` for results, limitations, and reproduction commands. Raw new experiments are retained in `results/v745_controls.jsonl`, `results/v746_cohorts.jsonl`, `results/v748_real_null.jsonl`. Actual DANCo remains blocked by dependency availability and duplicate embeddings; no fabricated estimate. No changes to legacy core. Remote commits may contain only a subset of local artifacts.

### v7.50–v7.59

See `notes/v750_759.md` for independent window-matched null calibration, synthetic estimator benchmarks, exact bit-budget identities and finite descent counterexamples. `results/v759_checkpoint.json` is the compact summary. The raw files and all seeds are retained in the archive. `collatz.v759_replay` independently reproduces the calibration aggregate. DANCo and Lean remain unvalidated in this environment.
