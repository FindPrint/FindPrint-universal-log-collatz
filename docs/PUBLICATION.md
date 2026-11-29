# Full-history publication and verification

The authoritative research history is the complete Git bundle, not the earlier partial `main` checkpoint. The destination is `https://github.com/FindPrint/FindPrint-universal-log-collatz.git`, branch `research-complete`. The historical local Git commits and tags are preserved by a normal Git push. The original source archive is included under `legacy/source_archive/` and checked against `SOURCE_ARCHIVE_SHA256.txt`.

## Publish a bundle

From a directory containing the downloaded bundle and standalone `publish_bundle.py`:

```sh
python publish_bundle.py UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle
```

Git must be installed and authenticated to GitHub. If prompted, use Git Credential Manager or your normal GitHub sign-in; never paste credentials into source files. The script clones and verifies the complete bundle in an isolated temporary directory, checks the manifest, uses an atomic non-force push of the research branch and tags, and reads the remote refs to verify success. It does not change `main`. No partial checkpoint is presented as full publication.

If the existing branch has diverged, stop and review the histories. Do not overwrite or force-push. The repository owner may select `research-complete` as the default branch in GitHub settings after verifying that it contains the intended complete tree. Retain `main` as the earlier checkpoint unless a separately reviewed merge is desired.

## Ongoing checkpoints

For each research version: run the relevant tests, retain raw and negative results, update `MANIFEST_SHA256.json`, commit all artifacts, tag the validated checkpoint, push the branch and tags, and verify the remote head and file tree. When direct publication is unavailable, create a complete incremental Git bundle and report the exact missing remote state. The next full bundle is published with the same command; fast-forward updates retain all prior history.

## Verification

After publishing, clone `research-complete`, then run:

```sh
python scripts/verify_manifest.py
python -m pip install -r requirements-statistics.txt
python -m unittest discover -s tests -v
python -m collatz.v759_replay results/v750_calibration.jsonl results/v751_extra.jsonl --expected results/v759_checkpoint.json
```

The manifest checks archived bytes and coverage of tracked files, not the correctness of mathematical conclusions. Regression tests and regeneration checks provide additional independent evidence. GitHub Actions is a reproducibility aid, not a claim of formal verification.
