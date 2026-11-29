"""Verify every recorded SHA-256 and, in a Git checkout, manifest coverage."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "MANIFEST_SHA256.json"
ARCHIVE = "legacy/source_archive/UNIVERSAL_LOG_COLLATZ_ARCHIVE_GENERALE_COMPLETE.zip"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def tracked(root):
    if not (root / ".git").exists():
        return None
    data = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    return {p.decode("utf-8") for p in data.split(b"\0") if p} - {MANIFEST}


def verify(root=ROOT):
    root = Path(root).resolve()
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    errors = []
    for name, digest in manifest.items():
        path = root / name
        if not path.resolve().is_relative_to(root) or not path.is_file():
            errors.append(f"Missing or invalid path: {name}")
        elif sha256(path) != digest:
            errors.append(f"Checksum mismatch: {name}")
    paths = tracked(root)
    if paths is not None:
        errors.extend(f"Unlisted tracked file: {p}" for p in sorted(paths - manifest.keys()))
        errors.extend(f"Manifest entry not tracked: {p}" for p in sorted(manifest.keys() - paths))
    expected = (root / "SOURCE_ARCHIVE_SHA256.txt").read_text().split()[0]
    if manifest.get(ARCHIVE) != expected:
        errors.append("Original archive missing from manifest or original checksum differs")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {len(manifest)} file checksums and original source archive SHA-256.")
    return len(manifest)


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT)
