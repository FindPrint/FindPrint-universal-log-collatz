"""Restore the v7.59 Git bundle in the current directory and verify its SHA-256."""
import hashlib
import tempfile
from pathlib import Path


TRANSPORT = Path(__file__).resolve().parent
BUNDLE_NAME = "UNIVERSAL_LOG_COLLATZ_complete_v7.59.git.bundle"
BUNDLE_SHA256 = "5a163a612ddef02a40893f20fc7315330d42081b5ef6a7ef95620f90e1b9618c"
BUNDLE_SIZE = 54_952_848
PART_COUNT = 62


def restore():
    output = Path.cwd() / BUNDLE_NAME
    if output.exists():
        with output.open("rb") as existing:
            if hashlib.file_digest(existing, "sha256").hexdigest() == BUNDLE_SHA256:
                print(f"Verified existing bundle {output}")
                return
        raise FileExistsError(f"A different file already exists at {output}")

    checksums = (TRANSPORT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    if len(checksums) != PART_COUNT:
        raise ValueError(f"Expected {PART_COUNT} entries in transport/SHA256SUMS")
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / BUNDLE_NAME
        with temporary.open("wb") as stream:
            for index, line in enumerate(checksums):
                expected, name = line.split()
                if name != f"parts/part-{index:05d}.bin":
                    raise ValueError(f"Unexpected part name at index {index}: {name}")
                data = (TRANSPORT / name).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError(f"SHA-256 mismatch in {name}")
                digest.update(data)
                stream.write(data)
        if temporary.stat().st_size != BUNDLE_SIZE or digest.hexdigest() != BUNDLE_SHA256:
            raise ValueError("The assembled bundle differs from the v7.59 original")
        temporary.replace(output)
    print(f"Verified and restored {output}")


if __name__ == "__main__":
    restore()
