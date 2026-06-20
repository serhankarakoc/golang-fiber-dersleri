#!/usr/bin/env python3
"""Bölüm 5–9 ve Ekler ders dosyalarını CURRICULUM_2'den üretir."""
from __future__ import annotations

import re
from pathlib import Path

from curriculum_data_2 import CURRICULUM_2

ROOT = Path(__file__).resolve().parent.parent
EGITIM = ROOT / "egitim"

SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)

BOLUM_TITLES = {
    "05": "Bölüm 5 — İleri Seviye Go + Fiber",
    "06": "Bölüm 6 — Test, Kalite ve CI/CD",
    "07": "Bölüm 7 — Üretim Ortamına Hazırlık",
    "08": "Bölüm 8 — Capstone Proje: TaskFlow API",
    "09": "Bölüm 9 — Uzmanlık ve Mimari",
    "ekler": "Ekler",
}

LEVEL_LABEL = {
    "🟢": "Başlangıç",
    "🟡": "Orta",
    "🔴": "İleri",
    "🏆": "Uzman",
    "📎": "Referans",
}


def num_to_filename(bolum: str, num: str, slug: str) -> str:
    if bolum == "ekler":
        return f"ek-{num.lower()}-{slug}.md"
    parts = num.split(".")
    rest = "-".join(p.zfill(2) for p in parts[1:])
    return f"{bolum}-{rest}-{slug}.md"


def folder_for(bolum: str) -> Path:
    if bolum == "ekler":
        return EGITIM / "ekler"
    return EGITIM / f"bolum-{bolum}"


def is_go_topic(title: str, modul: str) -> bool:
    keywords = (
        "go ", "fiber", "goroutine", "pprof", "sync.", "context", "jwt",
        "docker", "kubernetes", "postgres", "redis", "test", "benchmark",
        "middleware", "grpc", "sse", "websocket", "cron", "tls", "http",
    )
    t = (title + " " + modul).lower()
    return any(k in t for k in keywords) or "`" in title


def sample_code(title: str, bolum: str) -> str:
    if "test" in title.lower() or bolum == "06":
        return """```go
func TestHealth(t *testing.T) {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    resp, err := app.Test(httptest.NewRequest("GET", "/health", nil))
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != 200 {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```"""
    if "docker" in title.lower() or bolum == "07":
        return """```dockerfile
FROM golang:1.26 AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /api ./cmd/api

FROM gcr.io/distroless/static-debian12
COPY --from=builder /api /api
USER nonroot:nonroot
ENTRYPOINT ["/api"]
```"""
    if bolum == "08":
        return """```go
// TaskFlow — handler iskeleti
func (h *TaskHandler) Create(c fiber.Ctx) error {
    var in CreateTaskInput
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusUnprocessableEntity, err.Error())
    }
    task, err := h.svc.Create(c.Context(), in)
    if err != nil {
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(task)
}
```"""
    return """```go
app := fiber.New(fiber.Config{
    Immutable: true,
})
app.Get("/api/status", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"ok": true})
})
if err := app.Listen(":3000"); err != nil {
    log.Fatal(err)
}
```"""


def build_nedir(item: dict) -> str:
    title = item["title"]
    modul = item["modul"]
    num = item["num"]
    if item["bolum"] == "ekler":
        return (
            f"**Ek {num}** — {title}\n\n"
            f"Bu ek, eğitim boyunca ihtiyaç duyacağın hızlı referans materyalidir. "
            f"Ana ders akışını durdurmadan bakabileceğin özet, şablon veya kontrol listesi içerir."
        )
    return (
        f"**Ders {num}** kapsamında **{title}** konusunu ele alıyoruz.\n\n"
        f"Bağlam: {modul}.\n\n"
        f"Bu ders, Go 1.26.4 ve Fiber v3 ekosisteminde üretim kalitesine yaklaşırken "
        f"pratikte en çok karşılaşılan senaryolardan birini açıklar."
    )


def build_neden(item: dict) -> str:
    bolum = item["bolum"]
    title = item["title"].lower()
    if bolum == "06":
        return (
            "Test ve CI/CD olmadan kod değişikliği kör uçuştur. Regresyon, güvenlik açığı "
            "ve deploy felaketlerini erken yakalamak için bu konular zorunludur."
        )
    if bolum == "07":
        return (
            "Lokalde çalışan kod üretimde farklı davranır. Container, secret, health check "
            "ve gözlemlenebilirlik olmadan API'yi güvenle yayınlayamazsın."
        )
    if bolum == "08":
        return (
            "TaskFlow capstone projesi, Bölüm 0–7'de öğrendiklerini tek bir gerçek ürün "
            "iskeletinde birleştirir. Portfolyo ve mülakat için somut kanıt oluşturursun."
        )
    if bolum == "09":
        return (
            "Senior seviyede kod yazmak yetmez; mimari karar, trade-off ve operasyonel "
            "düşünce gerekir. Bu ders gerçek dünya senaryolarında yön vermeni sağlar."
        )
    if bolum == "ekler":
        return "Tekrar eden arama ve kopyala-yapıştır işlerini hızlandırır; tutarlılık sağlar."
    if "performans" in title or "benchmark" in title or "pprof" in title:
        return "Yavaş API maliyet, kötü UX ve ölçeklenememe demektir. Ölçmeden optimize edemezsin."
    if "tls" in title or "shutdown" in title or "proxy" in title:
        return "Üretim trafiği güvenli, kesintisiz ve doğru IP/header bilgisiyle işlenmelidir."
    if "observability" in item["modul"].lower() or "opentelemetry" in title or "sentry" in title:
        return "Dağıtık sistemde 'ne oldu?' sorusuna log, metrik ve trace olmadan cevap veremezsin."
    if "websocket" in title or "sse" in title or "socket" in title:
        return "Gerçek zamanlı bildirim, chat ve canlı dashboard için push tabanlı iletişim şarttır."
    if "job" in title or "cron" in title or "queue" in title:
        return "Ağır işleri istek süresinden ayırmak API'nin responsive kalmasını sağlar."
    return (
        "İleri seviye Go + Fiber bilgisi, demo projeden üretim sistemine geçişin anahtarıdır. "
        "Bu konu atlanırsa ileride pahalı refactor ve outage riski doğar."
    )


def build_nasil(item: dict) -> str:
    title = item["title"]
    code = sample_code(title, item["bolum"]) if is_go_topic(title, item["modul"]) else ""
    steps = (
        f"1. **Hedefi netleştir:** {title}\n"
        f"2. **Minimum örnek** oluştur ve lokalde çalıştır.\n"
        f"3. **Kenar durumları** ekle (hata, timeout, iptal).\n"
        f"4. **Gözlemle:** log/metric/trace ile davranışı doğrula.\n"
        f"5. **Dokümante et:** README veya OpenAPI'ye not düş.\n"
    )
    if code:
        return steps + "\n### Örnek\n\n" + code
    return steps


def build_dene(item: dict) -> str:
    num = item["num"]
    title = item["title"]
    if item["bolum"] == "ekler":
        return (
            f"1. Ek {num} dosyasını aç.\n"
            f"2. Kendi TaskFlow veya alıştırma projenle karşılaştır.\n"
            f"3. Eksik gördüğün 3 maddeyi kişisel notuna ekle."
        )
    return (
        f"1. Bu dersteki adımları sıfırdan uygula.\n"
        f"2. `{title}` ile ilgili küçük bir PoC (proof of concept) yaz.\n"
        f"3. Başarılı/başarısız senaryoyu bilerek tetikle ve çıktıyı kaydet.\n"
        f"4. Sonucu 5 cümlelik özet halinde `notlarim/{num}.md` dosyasına yaz."
    )


def default_hatalar(item: dict) -> list[tuple[str, str]]:
    return [
        ("Dokümantasyonu okumadan kopyala-yapıştır", "Önce resmi docs, sonra minimal örnek"),
        ("Sadece mutlu yol (happy path) testi", "Hata ve timeout senaryolarını da ekle"),
        ("Prod ayarını lokalde aynen kullanmak", "Ortam ayrımı: dev/staging/prod config"),
    ]


def build_quiz(item: dict) -> list[tuple[str, str]]:
    title = item["title"][:80]
    return [
        (f"{title} neden önemlidir?", "Üretim kalitesi, güvenlik veya performans için kritik bir adımdır."),
        ("Bu derste ilk yapılması gereken adım ne?", "Hedefi netleştirip minimal PoC oluşturmak."),
        ("En sık yapılan hata hangisidir?", "Kenar durumları ve gözlemlenebilirliği atlamak."),
    ]


def build_odev(item: dict) -> str:
    if item["bolum"] == "ekler":
        return (
            f"Ek {item['num']} içeriğini kendi proje reposuna uyarla: "
            f"en az bir şablonu kopyala, gerçek değerlerle doldur, README'ye link ver."
        )
    if item["bolum"] == "08":
        return (
            f"TaskFlow projesinde **{item['title']}** maddesini uygula. "
            f"Commit mesajında ders numarası ({item['num']}) geçsin."
        )
    return (
        f"**{item['title']}** konusunda çalışan küçük bir modül yaz. "
        f"En az 1 test ekle, README'ye nasıl çalıştırılacağını not et."
    )


def render_lesson(item: dict, next_item: dict | None) -> str:
    level = item["level"]
    level_txt = LEVEL_LABEL.get(level, "Orta")
    num = item["num"]
    title = item["title"]
    hatalar = default_hatalar(item)
    quiz = build_quiz(item)
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in hatalar)
    quiz_items = "\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_ans = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))

    if next_item:
        next_fn = num_to_filename(next_item["bolum"], next_item["num"], next_item["slug"])
        if next_item["bolum"] != item["bolum"]:
            next_link = f"../bolum-{next_item['bolum']}/{next_fn}" if next_item["bolum"] != "ekler" else f"../ekler/{next_fn}"
        else:
            next_link = next_fn
        nxt = f"→ [Ders {next_item['num']} — {next_item['title']}]({next_link})"
    else:
        nxt = "→ [Eğitim ana sayfası](../../EGITIM.md)"

    prereq = "Önceki dersler (Bölüm 0–4) ve ilgili modül dersleri"
    if item["bolum"] == "06":
        prereq = "Bölüm 4–5 tamamlanmış olmalı"
    elif item["bolum"] == "07":
        prereq = "Bölüm 6 (test temelleri)"
    elif item["bolum"] == "08":
        prereq = "Bölüm 0–7"
    elif item["bolum"] == "09":
        prereq = "Bölüm 8 capstone (tercihen)"
    elif item["bolum"] == "ekler":
        prereq = "Yok — referans materyal"

    return f"""# Ders {num} — {title}

{level} **Seviye:** {level_txt} | **Ön koşul:** {prereq}

---

## 1. Bu Nedir?

{build_nedir(item)}

## 2. Neden Lazım?

{build_neden(item)}

## 3. Nasıl Yapılır?

{build_nasil(item)}

## 4. Dene

{build_dene(item)}

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
{hata_tbl}

## 6. Mini Quiz

{quiz_items}

<details>
<summary>Cevap anahtarı</summary>

{quiz_ans}

</details>

## 7. Ödev

{build_odev(item)}

## Sonraki Ders

{nxt}
{SIGNATURE}"""


def write_if_needed(folder: Path, filename: str, content: str) -> bool:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    if path.exists() and path.stat().st_size > 500:
        return False
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")
    return True


def write_readme(bolum: str, lessons: list[dict]) -> bool:
    folder = folder_for(bolum)
    path = folder / "README.md"
    title = BOLUM_TITLES.get(bolum, f"Bölüm {bolum}")
    lines = [f"# {title}", "", "| # | Ders | Dosya |", "|---|------|-------|"]
    for it in lessons:
        fn = num_to_filename(it["bolum"], it["num"], it["slug"])
        lines.append(f"| {it['num']} | {it['title']} | [{fn}]({fn}) |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)")
    lines.append("")
    content = "\n".join(lines)
    if path.exists() and path.stat().st_size > 500:
        return False
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")
    return True


def main() -> None:
    generated = 0
    by_bolum: dict[str, list[dict]] = {}
    for item in CURRICULUM_2:
        by_bolum.setdefault(item["bolum"], []).append(item)

    for i, item in enumerate(CURRICULUM_2):
        folder = folder_for(item["bolum"])
        filename = num_to_filename(item["bolum"], item["num"], item["slug"])
        next_item = CURRICULUM_2[i + 1] if i + 1 < len(CURRICULUM_2) else None
        content = render_lesson(item, next_item)
        if write_if_needed(folder, filename, content):
            generated += 1

    for bolum, lessons in by_bolum.items():
        if write_readme(bolum, lessons):
            generated += 1

    print(f"\nToplam yeni dosya: {generated}")
    return generated


if __name__ == "__main__":
    main()
