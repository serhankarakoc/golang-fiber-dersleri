#!/usr/bin/env python3
"""Git geçmişindeki tüm commitleri Serhan KARAKOÇ yapar, Cursor co-author siler."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTHOR_NAME = "Serhan KARAKOÇ"
AUTHOR_EMAIL = "serhankarakoc@users.noreply.github.com"


def git(*args: str, capture: bool = False) -> str:
    r = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=capture,
        text=True,
        check=True,
    )
    return r.stdout if capture else ""


def clean_message(msg: str) -> str:
    lines = [ln for ln in msg.splitlines() if "Co-authored-by: Cursor" not in ln]
    return "\n".join(lines).strip() + "\n"


def author_env() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_AUTHOR_NAME"] = AUTHOR_NAME
    env["GIT_AUTHOR_EMAIL"] = AUTHOR_EMAIL
    env["GIT_COMMITTER_NAME"] = AUTHOR_NAME
    env["GIT_COMMITTER_EMAIL"] = AUTHOR_EMAIL
    return env


def commit_with_message(msg: str) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, suffix=".txt") as f:
        f.write(msg)
        path = f.name
    try:
        subprocess.run(
            ["git", "commit", "-F", path],
            cwd=ROOT,
            env=author_env(),
            check=True,
        )
    finally:
        os.unlink(path)


def main() -> None:
    hashes = git("log", "--reverse", "--format=%H", "HEAD", capture=True).strip().splitlines()
    if not hashes:
        print("Commit yok.")
        sys.exit(1)

    entries: list[tuple[str, str]] = []
    for h in hashes:
        tree = git("rev-parse", f"{h}^{{tree}}", capture=True).strip()
        msg = git("log", "-1", "--format=%B", h, capture=True)
        entries.append((tree, clean_message(msg)))

    try:
        git("branch", "-D", "backup-before-author-fix")
    except subprocess.CalledProcessError:
        pass
    git("branch", "backup-before-author-fix", "HEAD")

    git("checkout", "--orphan", "main-fixed")
    subprocess.run(["git", "rm", "-rf", "--cached", "."], cwd=ROOT, capture_output=True)

    for i, (tree, msg) in enumerate(entries):
        git("read-tree", tree)
        git("checkout-index", "-a", "-f")
        subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
        if i == 0:
            commit_with_message(msg)
        else:
            commit_with_message(msg)

    git("branch", "-M", "main")
    print(f"Tamamlandi: {len(entries)} commit yeniden yazildi.")
    for line in git("log", "--format=%h | %an <%ae>", "HEAD", capture=True).strip().splitlines():
        print(" ", line)
    co = git("log", "--format=%b", "HEAD", capture=True)
    if "Co-authored-by: Cursor" in co:
        print("UYARI: Hala Co-authored-by var!")
        sys.exit(1)


if __name__ == "__main__":
    main()
