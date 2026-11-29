# Research publication and historical recovery

The v7.60 tree brings the complete research history and the earlier default-branch checkpoint together. All scientific files and both archives are accessible directly from the default checkout. The [current release](https://github.com/FindPrint/FindPrint-universal-log-collatz/releases/tag/v7.60) and [citation](CITATION.cff) identify the reproducible version.

## Recover the archived research history

The 62 files in [transport/parts](transport/parts) reconstruct the original 54,952,848-byte v7.59 bundle. Its SHA-256 is `5a163a612ddef02a40893f20fc7315330d42081b5ef6a7ef95620f90e1b9618c`. From the root of the checkout, use Git and Python 3.11 or later.

```sh
python transport/restore_bundle.py
git bundle verify UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle
git clone UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle collatz-v759
cd collatz-v759
python scripts/verify_manifest.py
```

The recovery script verifies each part, the assembled size, and its SHA-256. The v7.59 scientific checkpoint has 36 commits, 129 tracked files and an inventory of 128 checksums. The 33 historical tags retain their original object IDs. [Original publication tag](https://github.com/FindPrint/FindPrint-universal-log-collatz/tree/research-publication-v7.59) · [Original import run](https://github.com/FindPrint/FindPrint-universal-log-collatz/actions/runs/46306343186)
