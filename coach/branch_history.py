"""Build an offline view of working files and committed local practice branches."""

import shutil
import subprocess
import tarfile
from io import BytesIO

from .catalog import CATALOG


def _git(root, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=check,
    )


def collect(root, destination):
    practice = root / "practice"
    if practice.is_dir():
        shutil.copytree(
            practice, destination / "practice", symlinks=True,
            ignore=shutil.ignore_patterns("__pycache__", ".coach-tmp-*", ".coach-test-*"),
        )
    repo = _git(root, "rev-parse", "--show-toplevel", check=False)
    if repo.returncode or repo.stdout.decode().strip() != str(root):
        return

    current = _git(root, "symbolic-ref", "--quiet", "--short", "HEAD", check=False)
    active = current.stdout.decode().strip()
    refs = _git(
        root, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads/practice/",
    ).stdout.decode().splitlines()
    problem_paths = {f"practice/{pid:04}-{p['slug']}" for pid, p in CATALOG.items()}
    for ref in refs:
        branch, commit = ref.split()
        if branch == active or branch not in problem_paths:
            continue
        if _git(root, "cat-file", "-e", f"{commit}:{branch}", check=False).returncode:
            continue
        archive = _git(root, "archive", commit, "--", branch).stdout
        target = destination / branch
        if target.is_symlink():
            target.unlink()
        elif target.is_dir():
            shutil.rmtree(target)
        with tarfile.open(fileobj=BytesIO(archive)) as data:
            data.extractall(destination, filter="data")
