#!/usr/bin/env python3
"""Bölüm 4 — 57 ders dosyasını tam Türkçe içerikle üretir (üzerine yazar)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "egitim" / "bolum-04"

SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)


def L(
    num: str,
    title: str,
    level: str,
    sure: str,
    prereq: str,
    nedir: str,
    neden: str,
    nasil: str,
    dene: str,
    hatalar: list[tuple[str, str]],
    quiz: list[tuple[str, str]],
    odev: str,
    next_link: str | None,
    next_title: str | None,
) -> str:
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in hatalar)
    quiz_q = "\n\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_a = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))
    nxt = (
        f"→ [{next_title}]({next_link})"
        if next_link
        else "→ [Bölüm 5](../bolum-05/README.md)"
    )
    seviye = "Başlangıç" if "🟢" in level else ("İleri" if "🔴" in level else "Orta")
    return f"""# Ders {num} — {title}

{level} **Seviye:** {seviye}  
**Süre:** {sure}  
**Ön koşul:** {prereq}

---

## 1. Bu Nedir?

{nedir}

---

## 2. Neden Lazım?

{neden}

---

## 3. Nasıl Yapılır?

{nasil}

---

## 4. Dene

{dene}

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
{hata_tbl}

---

## 6. Mini Quiz

{quiz_q}

<details>
<summary>Cevap anahtarı</summary>

{quiz_a}

</details>

---

## 7. Ödev

{odev}

---

## Sonraki Ders

{nxt}
{SIGNATURE}"""


def load_lessons() -> list[dict]:
    spec = importlib.util.spec_from_file_location(
        "bolum04_data", ROOT / "scripts" / "_bolum04_data.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.LESSONS


def main() -> None:
    lessons = load_lessons()
    OUT.mkdir(parents=True, exist_ok=True)
    for d in lessons:
        content = L(
            num=d["num"],
            title=d["title"],
            level=d["level"],
            sure=d["sure"],
            prereq=d["prereq"],
            nedir=d["nedir"],
            neden=d["neden"],
            nasil=d["nasil"],
            dene=d["dene"],
            hatalar=d["hatalar"],
            quiz=d["quiz"],
            odev=d["odev"],
            next_link=d.get("next_link"),
            next_title=d.get("next_title"),
        )
        path = OUT / d["file"]
        path.write_text(content, encoding="utf-8")
        print(f"  wrote {path.relative_to(ROOT)}")
    print(f"\nToplam {len(lessons)} ders yazıldı.")


if __name__ == "__main__":
    main()
