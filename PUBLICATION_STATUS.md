# Publication status — v7.59

This branch is the source-level checkpoint. It contains the exact available local research sources, tests, compact results, English notes and the expected full manifest. The complete Git history and all raw files are in the verified full bundle (36 commits, 33 tags, 129 files; head `c1e9bb62459bd014013d2e902cae7dd0a8ec7032`). Do not call this a complete release until the missing files and historical refs are imported. GitHub Actions is intentionally not installed on this incomplete tree. The original source archive and larger raw data remain preserved in the full bundle.

## Recover the archived research history

The 62 files in `transport/parts/` reconstruct the original 54,952,848-byte Git bundle. Its SHA-256 is `5a163a612ddef02a40893f20fc7315330d42081b5ef6a7ef95620f90e1b9618c`. From a checkout of this branch, run these commands with Git and Python 3.11 or later.

```sh
python transport/restore_bundle.py
git bundle verify UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle
git clone UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle collatz-v759
cd collatz-v759
python scripts/verify_manifest.py
```

The restoration script checks each part against `transport/SHA256SUMS` and the assembled bundle against its original SHA-256. The recovered checkout contains the paths listed below.

## Paths absent from the source-level checkpoint on main

- `.github/workflows/research.yml`
- `legacy/source_archive/UNIVERSAL_LOG_COLLATZ_ARCHIVE_GENERALE_COMPLETE.zip`
- `results/v718.json`
- `results/v718_raw.csv`
- `results/v721_paths.jsonl`
- `results/v725.json`
- `results/v725_short_windows.json`
- `results/v736.jsonl`
- `results/v745_controls.jsonl`
- `results/v746_cohorts.jsonl`
- `results/v748_real_null.jsonl`
- `results/v750_calibration.jsonl`
- `results/v750_summary.json`
- `results/v751_extra.jsonl`
- `results/v751_summary.json`
- `results/v752_755.jsonl`
