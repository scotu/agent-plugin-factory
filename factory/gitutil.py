"""Thin git wrapper. Every call carries the factory's commit identity, so builds look the same on any machine."""
import os
import subprocess
from pathlib import Path

IDENTITY = ("-c", "user.name=agent-plugin-factory", "-c", "user.email=agent-plugin-factory@localhost")


class GitError(RuntimeError):
    pass


def run(repo: Path, *args: str, text: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *IDENTITY, *args], cwd=repo, capture_output=True, text=text)


def git(repo: Path, *args: str) -> str:
    result = run(repo, *args)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise GitError(f"git {' '.join(args)} failed in {repo}:\n{detail}")
    return result.stdout.strip()


def diff_names(repo: Path, *args: str) -> list[str]:
    """Read paths without Git quoting, whitespace trimming or newline translation."""
    result = run(repo, "diff", "--name-only", "-z", *args, text=False)
    if result.returncode:
        detail = os.fsdecode(result.stderr or result.stdout).strip()
        raise GitError(f"git diff --name-only -z {' '.join(args)} failed in {repo}:\n{detail}")
    return [os.fsdecode(path) for path in result.stdout.split(b"\0") if path]


def ok(repo: Path, *args: str) -> bool:
    return run(repo, *args).returncode == 0


def has_branch(repo: Path, name: str) -> bool:
    return ok(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}")


def is_dirty(repo: Path) -> bool:
    """Uncommitted changes, untracked files, or a merge that was started but not committed."""
    return bool(git(repo, "status", "--porcelain")) or ok(repo, "rev-parse", "--verify", "--quiet", "MERGE_HEAD")
