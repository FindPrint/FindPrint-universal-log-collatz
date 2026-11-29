# UNIVERSAL_LOG Collatz research

This project studies exact Collatz valuation words, finite descent certificates, and 29 complexity estimators. The current release is [v7.60](https://github.com/FindPrint/FindPrint-universal-log-collatz/releases/tag/v7.60). The default branch contains the research code, raw data and version history. The [citation file](CITATION.cff) gives the version to cite.

## Reproduce the research

Use CPython 3.13.5 for numerical reproduction. The exact arithmetic modules only need the Python standard library.

```sh
git clone https://github.com/FindPrint/FindPrint-universal-log-collatz.git
cd FindPrint-universal-log-collatz
git checkout v7.60
python -m pip install -r requirements-statistics.txt -r requirements-danco.txt
python scripts/verify_manifest.py
python -m unittest discover -s tests -v
python -m collatz.v760_verify --all --workers 2
```

The two new cohorts contain 16 pairs of independent integer and geometric paths. The mean paired change in valuation autocorrelation was −0.0531 with a 95% bootstrap interval of [−0.1111, 0.0023]. Four original noise diagnostics are retained for every rolling estimator sequence, with missing and constant outputs preserved. The primary interval includes zero. [Protocol](notes/v760_protocol.md) · [Results and raw data](notes/v760.md)

## Restore the historical archive

The 62 recovery parts reconstruct the complete v7.59 Git bundle. From the repository root, run `python transport/restore_bundle.py`, then follow the [archive verification instructions](PUBLICATION_STATUS.md). The full original v7.6–v7.13 source archive is also present in [legacy/source_archive](legacy/source_archive). The [publication guide](docs/PUBLICATION.md) explains the two histories.

## Research index

| Version | Question and evidence | Reproduction entry point |
|---|---|---|
| v7.13 | Historical universal engine, certificate and verifier in [legacy](legacy) | [Original research note](legacy/COLLATZ_v7.13.0_RESEARCH_NOTE.md) |
| v7.14–17 | [Rational dyadic certificate](notes/v7.14.md), weighted prefix counts, finite cylinder exclusions and adversarial starts | `python -m collatz.reproduce_exact` |
| v7.18–20 | [Estimator pilot](notes/v7.18.md), non-descent lemma and [finite descent below 2^25](notes/v7.20.md) | `python -m collatz.v720` |
| v7.21–23 | [Uniform-residue null](notes/v721.md), [cylinder composition](notes/v722.md) and [finite cycle bounds](notes/v723.md) | `python -m collatz.v721 --legacy`, then `python -m collatz.v722` and `python -m collatz.v723` |
| v7.24–40 | [DANCo and paired pilots](notes/v724_726.md), [block defects](notes/v727_730.md), [mixed blocks and estimator windows](notes/v731_740.md) | `python -m collatz.v740_danco` |
| v7.44–49 | [Window overlap, estimator availability and realized permutations](notes/v744_749.md) | `python -m collatz.v748_real_null` |
| v7.50–59 | [Calibration, synthetic benchmarks, bit-budget identities and growth-family erratum](notes/v750_759.md) | `python -m collatz.v759_replay results/v750_calibration.jsonl results/v751_extra.jsonl --expected results/v759_checkpoint.json` |
| v7.60 | [Censoring correction, two new cohorts and the bit-boundary pilot](notes/v760.md) | `python -m collatz.v760_pilot --with-danco --output ../collatz-v760-fresh` |

## Scope of the evidence

Lean 4.19.0 checks three statements: the elementary non-descent bound, block-defect composition and an affine identity. Run `lake build` in [formal](formal) with the pinned toolchain. The finite counting certificates, numerical pilots and the open Collatz conjecture have separate scopes. Scientific notes state the assumptions and limits for each result.

The historical generators write into `results/`. Use a disposable checkout to reproduce an older release. The v7.60 pilot publishes into a new output directory. The extra DANCo dependencies are optional for users of the historical estimator registry. The [contribution standard](CONTRIBUTING.md) describes numerical tolerances, data retention and publication checks.
