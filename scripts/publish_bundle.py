"""Verify and atomically publish a complete research bundle; never force-push."""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

REMOTE = "https://github.com/FindPrint/FindPrint-universal-log-collatz.git"
BRANCH = "research-complete"


def git(*args, cwd=None, capture=False):
    command = ["git", *map(str, args)]
    if capture:
        return subprocess.check_output(command, cwd=cwd, text=True).strip()
    subprocess.run(command, cwd=cwd, check=True)


def refs(output):
    return {name: sha for sha, name in (line.split() for line in output.splitlines() if line.strip())}


def publish(bundle, remote=REMOTE, branch=BRANCH, dry_run=False):
    bundle = Path(bundle).resolve(strict=True)
    git("check-ref-format", "--branch", branch)
    if branch == "main" or branch == "master":
        raise ValueError("Publish to a dedicated research branch, not main/master.")
    with tempfile.TemporaryDirectory(prefix="collatz-publish-") as directory:
        repo = Path(directory) / "research"
        git("clone", "--config", "core.autocrlf=false", bundle, repo)
        git("bundle", "verify", bundle, cwd=repo)
        subprocess.run([sys.executable, str(repo / "scripts/verify_manifest.py")], cwd=repo, check=True)
        git("fsck", "--full", cwd=repo)
        head = git("rev-parse", "HEAD", cwd=repo, capture=True)
        tags = refs(git("for-each-ref", "--format=%(objectname) %(refname)", "refs/tags", cwd=repo, capture=True))
        file_count = len(git("ls-files", cwd=repo, capture=True).splitlines())
        commit_count = git("rev-list", "--count", "HEAD", cwd=repo, capture=True)
        print(f"Snapshot: {head}; {file_count} tracked files; {commit_count} commits; {len(tags)} tags", flush=True)
        if dry_run:
            print("Local verification complete; no remote write requested.")
            return
        git("remote", "set-url", "origin", remote, cwd=repo)
        target = f"refs/heads/{branch}"
        git("push", "--atomic", "origin", f"HEAD:{target}", "--tags", cwd=repo)
        observed = refs(git("ls-remote", "--refs", "origin", target, "refs/tags/*", cwd=repo, capture=True))
        if observed.get(target) != head or any(observed.get(k) != v for k, v in tags.items()):
            raise RuntimeError("Remote verification failed; inspect branch and tag refs.")
        print(f"Verified remote {target} at {head}; all {len(tags)} tags confirmed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--remote", default=REMOTE)
    parser.add_argument("--branch", default=BRANCH)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    publish(args.bundle, args.remote, args.branch, args.dry_run)
