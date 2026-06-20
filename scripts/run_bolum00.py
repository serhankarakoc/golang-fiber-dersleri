#!/usr/bin/env python3
"""Bölüm 0 kalan dersleri üret ve çalıştır."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))

from generate_lessons import lesson, write_lesson, BOLUM_00, REMAINING_00, SIGNATURE  # noqa

def main():
    for d in REMAINING_00:
        content = lesson(
            bolum="00",
            filename=d["filename"],
            num=d["num"],
            title=d["title"],
            level=d["level"],
            prereq=d["prereq"],
            sure=d["sure"],
            nedir=d["nedir"],
            neden=d["neden"],
            nasil=d["nasil"],
            dene=d["dene"],
            hatalar=d["hatalar"],
            quiz=d["quiz"],
            odev=d["odev"],
            next_file=d.get("next_file"),
            next_title=d.get("next_title"),
        )
        write_lesson(BOLUM_00, d["filename"], content)
    print("Bölüm 0 tamamlandı.")

if __name__ == "__main__":
    main()
