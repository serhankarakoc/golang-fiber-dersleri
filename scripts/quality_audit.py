#!/usr/bin/env python3
"""Ders kalite denetimi — ince içerikleri listeler."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EGITIM = ROOT / "egitim"

SKIP = {"README.md", "ILERLEME.md"}


def audit(path: Path, content: str) -> dict:
    lines = content.splitlines()
    n = len(lines)
    code_blocks = content.count("```") // 2
    has_analogy = any(
        w in content.lower()
        for w in ("analoji", "örnek:", "günlük hayat", "restoran", "garson")
    )
    dene_match = re.search(r"## 4\. Dene\n\n(.+?)(?=\n## |\n---|\Z)", content, re.S)
    dene_len = len(dene_match.group(1).strip()) if dene_match else 0
    quiz_count = len(re.findall(r"\*\*S\d+:", content))
    has_details = "<details>" in content
    has_sonraki = "Sonraki Ders" in content
    table_rows = len(re.findall(r"^\|[^|]+\|", content, re.M)) - 1  # header sep

    issues = []
    if n < 110:
        issues.append("kisa")
    if code_blocks < 2:
        issues.append("az_kod")
    if dene_len < 80:
        issues.append("ince_dene")
    if quiz_count < 3:
        issues.append("az_quiz")
    if not has_details:
        issues.append("quiz_cevap_yok")
    if not has_analogy and "ekler" not in str(path):
        issues.append("analoji_yok")
    if not has_sonraki and "ekler" not in str(path):
        issues.append("sonraki_yok")
    if table_rows < 2 and "ekler" not in str(path):
        issues.append("az_tablo")

    score = 10 - len(issues)
    return {
        "path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "lines": n,
        "code": code_blocks,
        "dene_len": dene_len,
        "quiz": quiz_count,
        "issues": issues,
        "score": max(0, score),
    }


def main() -> None:
    results = []
    for p in sorted(EGITIM.rglob("*.md")):
        if p.name in SKIP:
            continue
        content = p.read_text(encoding="utf-8")
        results.append(audit(p, content))

    results.sort(key=lambda r: (r["score"], r["lines"]))
    thin = [r for r in results if "ekler" not in r["path"] and r["score"] <= 5]
    print(f"Toplam ders: {len(results)}")
    print(f"Dusuk kalite (skor<=5, ekler haric): {len(thin)}")
    print("\nEn dusuk 40:")
    for r in results[:40]:
        if "ekler" in r["path"]:
            continue
        print(
            f"  skor={r['score']} lines={r['lines']:3d} "
            f"code={r['code']} quiz={r['quiz']} dene={r['dene_len']:3d} "
            f"| {r['issues']} | {r['path']}"
        )

    by_issue = {}
    for r in results:
        if "ekler" in r["path"]:
            continue
        for i in r["issues"]:
            by_issue[i] = by_issue.get(i, 0) + 1
    print("\nSorun dagilimi:")
    for k, v in sorted(by_issue.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
