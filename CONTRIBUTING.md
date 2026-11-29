# Research contribution and publication standard

All new code, comments, scientific notes, commit messages, release notes, and user-facing repository documentation must be written in English. Preserve historical source artifacts byte-for-byte, including original-language files. Translate or annotate historical documentation in separate, clearly identified changes.

## Research acceptance criteria

1. Every experiment has a versioned source module, documented command, inputs, seed(s), parameters, dependency versions, and explicit stopping/censoring rules.
2. Keep raw data and every estimator output, including zero, constant, monotone, missing, nonfinite, and failed results. Record reason codes; do not silently impute, remove, clip, or compress data. Retain the 29 historical estimator slots and the four original noise diagnostics. Supplemental calibration must not silently replace them or change the historical T_log/Q/z-score semantics.
3. Keep exact arithmetic certificates separate from statistical evidence. Label conjectures, assumptions, finite computations, analytic proofs, and compiled formal proofs separately. Preserve counterexamples and negative results. A test-double success is not validation of the real DANCo backend.
4. Statistical null models must match the question being tested and preserve the relevant preprocessing/window layout; declare pairing, independent units, multiple-testing families and uncertainty. Keep Monte Carlo seeds and raw trajectories.
5. Run the relevant regression tests, regenerate deterministic artifacts where feasible, and record environment, failures, and skipped checks. Use pinned dependencies. Benchmark expensive estimators without silently changing their algorithms or random sequences.
6. Commit the code, raw outputs, logs, notes, tests, and updated SHA-256 manifest. Use meaningful English commit messages and immutable version tags. A release is complete only after the remote branch head and all required artifacts/tags have been verified. Report partial publication explicitly; preserve a full Git bundle if a transport fails.
7. Never force-push, rewrite earlier results, or declare a result reproduced simply because an artifact exists. Preserve historical branches and source archive bytes. Review public artifacts for secrets and private information before publication.

## Reproducibility gate

Run `python scripts/verify_manifest.py` and `python -m unittest discover -s tests -v` from a clean checkout after installing the pinned statistics dependencies. In a disposable checkout, execute the experiment-specific reproduction commands and compare deterministic outputs; distinguish bitwise checks from tolerance-based numerical comparisons. Document the status of unavailable optional dependencies and Lean compilation.
