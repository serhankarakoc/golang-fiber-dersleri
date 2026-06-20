#!/usr/bin/env python3
"""Kalite v2 düzeltmeleri: yanlış analoji, yanlış ipuçları, jenerik quiz temizliği."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EGITIM = ROOT / "egitim"
MARKER = "<!-- kalite-v2 -->"
MARKER2 = "<!-- kalite-v3 -->"

GENERIC_Q = "Fiber v3 ile v2 arasındaki handler imza farkı?"
GENERIC_A = "v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu."

SLUG_CATEGORY: list[tuple[str, str]] = [
    ("sharedstorage", "state"), ("sharedstate", "state"), ("app-state", "state"),
    ("dependson", "state"), ("services-bagimlik", "state"), ("oninit", "state"),
    ("routechain", "route"), ("removeroute", "route"), ("rebuildtree", "route"),
    ("route-prefix", "route"), ("domain-routing", "route"), ("404", "route"),
    ("405", "route"), ("501", "route"), ("constraint", "route"), ("route-grup", "route"),
    ("onlisten", "hook"), ("onshutdown", "hook"), ("hook", "hook"), ("prefork", "hook"),
    ("bind", "bind"), ("validator", "bind"), ("multipart", "bind"),
    ("acquireclient", "client"), ("hostclient", "client"), ("lbclient", "client"),
    ("retry", "client"), ("fasthttp-client", "client"),
    ("locals", "ctx"), ("cookie", "ctx"), ("redirect", "ctx"), ("sendstream", "ctx"),
    ("sendfile", "ctx"), ("attachment", "ctx"), ("redact", "ctx"), ("overrideparam", "ctx"),
    ("logger", "middleware"), ("cors", "middleware"), ("csrf", "middleware"),
    ("recover", "middleware"), ("jwt", "middleware"), ("session", "middleware"),
    ("repository", "db"), ("migration", "db"), ("postgres", "db"), ("redis", "db"),
    ("transaction", "db"), ("bcrypt", "db"), ("pagination", "api"), ("errorhandler", "api"),
]

from upgrade_quality import (  # noqa: E402
    ANALOGIES,
    PRODUCTION_TIPS,
    QUIZ_EXTRA,
    DEFAULT_QUIZ_EXTRA,
    EXTRA_ERRORS,
    DEFAULT_ERRORS,
    extract_title,
    detect_category,
)


def slug_category(path: str) -> str | None:
    low = path.lower()
    for slug, cat in SLUG_CATEGORY:
        if slug in low:
            return cat
    return None


def fix_file(path: Path) -> bool:
    content = path.read_text(encoding="utf-8")
    if MARKER not in content:
        return False
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    title = extract_title(content)
    cat = slug_category(rel) or detect_category(rel, title, content)

    changed = False

    # Yanlış hook analojisi state/route dosyalarında
    wrong_hook = ANALOGIES["hook"].strip()
    if cat != "hook" and wrong_hook in content:
        correct = ANALOGIES.get(cat, ANALOGIES["fiber"]).strip()
        content = content.replace(wrong_hook, correct)
        changed = True

    # Yanlış hook üretim ipuçları
    wrong_tips = PRODUCTION_TIPS["hook"].strip()
    correct_tips = PRODUCTION_TIPS.get(cat, PRODUCTION_TIPS["fiber"]).strip()
    if cat != "hook" and wrong_tips in content and correct_tips != wrong_tips:
        content = content.replace(wrong_tips, correct_tips)
        changed = True

    # Jenerik S4/C4 kaldır — kategori özel quiz ile değiştir
    if GENERIC_Q in content:
        extra = QUIZ_EXTRA.get(cat, DEFAULT_QUIZ_EXTRA)
        # S4 genelde jenerik — değiştir
        if len(extra) >= 2:
            new_q, new_a = extra[1]
            content = content.replace(f"**S4:** {GENERIC_Q}", f"**S4:** {new_q}")
            content = content.replace(f"**C4:** {GENERIC_A}", f"**C4:** {new_a}")
            changed = True

    if changed and MARKER2 not in content:
        content = content.replace(MARKER, f"{MARKER}\n{MARKER2}")

    if changed:
        path.write_text(content, encoding="utf-8")
    return changed


def main() -> None:
    n = 0
    for p in EGITIM.rglob("*.md"):
        if p.name in ("README.md", "ILERLEME.md"):
            continue
        if fix_file(p):
            n += 1
    print(f"Düzeltilen: {n}")


if __name__ == "__main__":
    main()
