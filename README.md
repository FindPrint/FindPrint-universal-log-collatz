# UNIVERSAL_LOG — Collatz research

Reproducible computational and mathematical research on the Collatz conjecture, exact valuation cylinders, arithmetic constraints, and the UNIVERSAL_LOG complexity estimators. This repository preserves the historical universal engine and extends it through independent, modular research. **The Collatz conjecture remains open.** No originality, universal convergence proof, or compiled formal proof is claimed.

## Repository scope and provenance

- `legacy/`: unchanged v7.13 universal engine, its original certificate and verifier, and the byte-for-byte source archive (v7.6–v7.13). Historical French documents and source artifacts are retained as received.
- `collatz/`: versioned Python research modules (v7.14–v7.59).
- `notes/`: mathematical derivations, experimental methods, results, counterexamples, and limitations.
- `results/`: raw JSONL/CSV, summaries, execution logs, fixed seeds, and diagnostic statuses.
- `tests/`: independent regression and arithmetic checks.
- `formal/`: Lean 4 source drafts; **not yet compiled or formally certified**.
- `scripts/`: integrity verification and safe full-history publication.
- `MANIFEST_SHA256.json`: SHA-256 of every tracked file except the manifest itself.
- `SOURCE_ARCHIVE_SHA256.txt`: original source archive checksum.
- `CONTRIBUTING.md`: publication and reproducibility requirements.

The complete research history, raw data and tests are published on [research-complete](https://github.com/FindPrint/FindPrint-universal-log-collatz/tree/research-complete). The [research-publication-v7.59 tag](https://github.com/FindPrint/FindPrint-universal-log-collatz/tree/research-publication-v7.59) identifies the verified snapshot of 36 commits and 129 tracked files. All 33 original tags resolve to the same objects as in the archival bundle. The separately initialized `main` branch holds the source-level checkpoint and all 62 recovery parts.

## Quick start

Python 3.13 is the reference environment. Clone the research branch, then run the checks from its root.

```sh
git clone --branch research-complete https://github.com/FindPrint/FindPrint-universal-log-collatz.git collatz-research
cd collatz-research
python scripts/verify_manifest.py
python -m pip install -r requirements-statistics.txt
python -m unittest discover -s tests -v
python -m collatz.reproduce_exact
python -m collatz.v720
python -m collatz.v721
python -m collatz.v722
python -m collatz.v723
python -m collatz.v759_replay results/v750_calibration.jsonl results/v751_extra.jsonl --expected results/v759_checkpoint.json
```

The exact arithmetic core requires only the Python standard library. The complete test suite and calibration replay require the pinned statistics dependencies. Timing and numerical results may vary across NumPy/SciPy/BLAS builds and architectures; recorded raw outputs are retained. Running a generator can overwrite that module's saved result file: reproduce in a fresh clone or disposable worktree, not over a frozen release. Use `COLLATZ_WORKERS` or module-specific worker flags to limit resource usage.

## Research milestones

| Versions | Research and status |
|---|---|
| v7.14–v7.17 | Rational dyadic certificate, prefix counting, finite cylinder solver, adversarial tests. See `notes/v7.14.md` through `notes/v7.17.md`. |
| v7.18–v7.20 | Descriptive 29-slot estimator pilot, uncompiled Lean draft, finite first-descent verification below 2^25. See `notes/v7.18.md` through `notes/v7.20.md`. |
| v7.21–v7.23 | Arithmetic nulls, cylinder composition, finite cycle exclusions conditional on the descent certificate. See `notes/v721.md`–`notes/v723.md`. |
| v7.24–v7.30 | Optional DANCo adapter, paired Monte Carlo pilot, repeated-block defect, canonical stabilization, finite descent checks. See `notes/v724_726.md` and `notes/v727_730.md`. |
| v7.31–v7.40 | Mixed-block defects, joint congruences, finite solver, aperiodic prefixes, Lyapunov obstructions, paired estimator pilot. See `notes/v731_740.md`. |
| v7.44–v7.49 | Estimator availability, window overlap, arithmetic null reconstruction, incremental canonical lifting, quality flags. See `notes/v744_749.md`. |
| v7.50–v7.59 | Window-matched null calibration, independent calibration replay, synthetic benchmarks, exact bit-budget identities, finite certificate gaps. See `notes/v750_759.md`. |

## Statistical reproduction

The historical 29 estimator slots and four original noise diagnostics are retained. The new calibration is supplemental, not a replacement. Constant and zero fluxes, missing positions, invalid outputs, and negative results remain documented. DANCo is an unvalidated optional adapter; the actual backend was unavailable in the recorded environment. Do not interpret 29 declared slots as 29 numerically validated estimators. Ripser was also unavailable in the recorded environment.

```sh
python -m collatz.v718
python -m collatz.v736 --paths 24 --workers 4
python -m collatz.v750_calibration
python -m collatz.v751_split_calibration
python -m collatz.v752_755_benchmark
python -m collatz.v756_758_arithmetic
python -m collatz.v759_replay results/v750_calibration.jsonl results/v751_extra.jsonl --expected results/v759_checkpoint.json
# Optional; benchmark the real backend before enabling it in research runs.
python -m pip install -r requirements-danco.txt
python -m collatz.v740_danco
```

The v7.50–v7.51 calibration uses independent fit/calibration/holdout cohorts and matched window overlap. It is a pilot; there is no familywise inference across all estimators, no claim of predictive accuracy, and no universal null model. See `results/v759_checkpoint.json` and `notes/v750_759.md` for the actual scope and results. The proof status, finite experiments, and unresolved questions are intentionally separated.

## Full-history publication

To recover v7.59 from a checkout of `main`, run `python transport/restore_bundle.py`. The restoration and verification commands are in [PUBLICATION_STATUS.md](PUBLICATION_STATUS.md#recover-the-archived-research-history).

The portable Git bundle includes all research commits, tags, raw data, tests and the original source archive. To publish it without rewriting the existing remote history, use the publication script from the downloaded bundle or its accompanying standalone copy:

```sh
python publish_bundle.py UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle
```

The script verifies the bundle, clones it into a temporary directory, checks the exact manifest and original archive hash, pushes `research-complete` and tags atomically, then verifies the remote branch and tags. It requires Git and write access to the dedicated repository. If a non-fast-forward update or tag conflict occurs, publication stops rather than overwriting existing history. See `docs/PUBLICATION.md`.
