"""Reassemble the immutable research bundle from verified transport blocks."""
import hashlib
import json
import sys
from pathlib import Path

def assemble(destination):
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "transport/READY.json").read_text())
    dest = Path(destination).resolve()
    tmp = dest.with_name(dest.name + ".partial")
    digest = hashlib.sha256()
    count = 0
    try:
        with tmp.open("wb") as out:
            for i, part in enumerate(manifest["parts"]):
                expected = f"transport/parts/part-{i:05d}.bin"
                if part["path"] != expected:
                    raise ValueError("Unexpected part sequence")
                data = (root / expected).read_bytes()
                if len(data) != part["size"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
                    raise ValueError("Part checksum mismatch: " + expected)
                git_hash = hashlib.sha1(f"blob {len(data)}".encode() + bytes([0]) + data).hexdigest()
                if git_hash != part["git_sha"]:
                    raise ValueError("Git blob mismatch: " + expected)
                digest.update(data)
                count += len(data)
                out.write(data)
        if count != manifest["bundle_size"] or digest.hexdigest() != manifest["bundle_sha256"]:
            raise ValueError("Bundle checksum mismatch")
        tmp.replace(dest)
    finally:
        if tmp.exists():
            tmp.unlink()
    print(f"Verified {len(manifest['parts'])} blocks and {count} bundle bytes.")
if __name__ == "__main__":
    assemble(sys.argv[1])
