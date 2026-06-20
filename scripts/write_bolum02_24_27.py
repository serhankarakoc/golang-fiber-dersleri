#!/usr/bin/env python3
"""Modül 2.4, 2.5, 2.6, 2.7 ders dosyalarını tam içerikle üretir (53 dosya)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "egitim" / "bolum-02"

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
        else "→ [Modül 2.8 — Storage](08-01-fiber-storage-arayuzu.md)"
    )
    seviye = "Başlangıç" if "🟢" in level else "Orta"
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
<summary>Cevap anahtarı (önce kendin dene)</summary>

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
    path = Path(__file__).parent / "_bolum02_24_27_data.py"
    spec = importlib.util.spec_from_file_location("bolum02_24_27_data", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod.LESSONS


def main() -> None:
    lessons = load_lessons()
    count = 0
    for item in lessons:
        path = OUT / item["file"]
        content = L(**{k: item[k] for k in item if k != "file"})
        path.write_text(content, encoding="utf-8")
        count += 1
        print(f"  wrote {path.name}")
    print(f"\nToplam: {count} dosya yazıldı.")


if __name__ == "__main__":
    main()
