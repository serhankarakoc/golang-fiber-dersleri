# -*- coding: utf-8 -*-
"""part1 (3 ders) + remaining (54 ders) → _bolum04_data.py"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def repr_str(s: str) -> str:
    return repr(s)


def repr_list_of_tuples(items: list[tuple[str, str]]) -> str:
    inner = ",\n        ".join(f"({repr(a)}, {repr(b)})" for a, b in items)
    return f"[\n        {inner},\n    ]"


def format_lesson(d: dict) -> str:
    lines = ["LESSONS.append(dict("]
    order = [
        "file", "num", "title", "level", "sure", "prereq",
        "nedir", "neden", "nasil", "dene", "hatalar", "quiz", "odev",
        "next_link", "next_title",
    ]
    for key in order:
        val = d[key]
        if key in ("hatalar", "quiz"):
            lines.append(f"    {key}={repr_list_of_tuples(val)},")
        elif key in ("next_link", "next_title") and val is None:
            lines.append(f"    {key}=None,")
        elif key in ("level", "sure", "prereq", "file", "num", "title", "odev", "next_link", "next_title"):
            lines.append(f"    {key}={repr(val)},")
        else:
            lines.append(f"    {key}={repr_str(val)},")
    lines.append("))")
    return "\n".join(lines)


def main() -> None:
    part1 = load_module("part1", ROOT / "_bolum04_data_part1.py")
    remaining = load_module("remaining", ROOT / "_bolum04_remaining.py")

    all_lessons = list(part1.LESSONS) + list(remaining.REMAINING)
    assert len(all_lessons) == 57, f"Beklenen 57 ders, bulunan {len(all_lessons)}"

    out_lines = [
        "# -*- coding: utf-8 -*-",
        '"""Bölüm 4 ders verisi — 57 ders."""',
        "from __future__ import annotations",
        "",
        "LESSONS: list[dict] = []",
        "",
        "# ═══════════════════════════════════════════════════════════════════",
        "# MODÜL 4.1 — Proje Mimarisi",
        "# ═══════════════════════════════════════════════════════════════════",
        "",
    ]

    module_markers = {
        "4.2.1": "\n# ═══════════════════════════════════════════════════════════════════\n# MODÜL 4.2 — REST API\n# ═══════════════════════════════════════════════════════════════════\n",
        "4.3.1": "\n# ═══════════════════════════════════════════════════════════════════\n# MODÜL 4.3 — SQL / PostgreSQL\n# ═══════════════════════════════════════════════════════════════════\n",
        "4.4.1": "\n# ═══════════════════════════════════════════════════════════════════\n# MODÜL 4.4 — Redis\n# ═══════════════════════════════════════════════════════════════════\n",
        "4.5.1": "\n# ═══════════════════════════════════════════════════════════════════\n# MODÜL 4.5 — Auth (JWT, bcrypt, RBAC)\n# ═══════════════════════════════════════════════════════════════════\n",
        "4.6.1": "\n# ═══════════════════════════════════════════════════════════════════\n# MODÜL 4.6 — File Upload / S3\n# ═══════════════════════════════════════════════════════════════════\n",
    }

    for d in all_lessons:
        if d["num"] in module_markers:
            out_lines.append(module_markers[d["num"]])
        out_lines.append(format_lesson(d))
        out_lines.append("")

    out_path = ROOT / "_bolum04_data.py"
    out_path.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"Wrote {out_path} with {len(all_lessons)} lessons")


if __name__ == "__main__":
    main()
