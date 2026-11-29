# Research versions and publication

The default branch and `research-complete` share the v7.60 research tree. Its merge retains the separately initialized checkpoint on `main` and the scientific lineage from `research-publication-v7.59`. The 62 recovery parts and original Git tags preserve the byte-for-byte v7.59 distribution. [Recovery instructions](../PUBLICATION_STATUS.md)

## Reproduce and cite a version

Clone the repository, check out the desired version tag and follow the [research instructions](../README.md). Use [CITATION.cff](../CITATION.cff) from that tag to identify the exact version. The manifest covers every tracked path except itself. Its entries include the original source archive and the recovery files.

## Publish a research update

Include the protocol, code, raw outputs, missing statuses, tests and a renewed manifest. Review changes against the last release, run the arithmetic regeneration checks and the model-specific reproduction command, and compile both Lean targets. Advance branches by fast-forward. Verify the branch and tag on GitHub and inspect the completed CI jobs.

For v7.60 the release job is restricted to a marked push on the default branch. It runs after both the numerical and Lean checks, verifies any existing tag against the commit, and creates the GitHub Release using the scientific note. An older repository can be restored with the [v7.59 instructions](../PUBLICATION_STATUS.md).
