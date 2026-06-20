#!/usr/bin/env python3
"""Bölüm 1–4 ders markdown dosyalarını CURRICULUM listesinden üretir."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))

from curriculum_data import CURRICULUM  # noqa: E402

EGITIM = ROOT / "egitim"
SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)

GO_KEYWORDS = (
    "go ", "goroutine", "channel", "struct", "slice", "map", "interface",
    "error", "context", "sync.", "fmt", "json", "sql", "testing", "crypto",
    "runtime", "pointer", "defer", "generic", "iota", "package", "import",
    "new(", "make(", "panic", "recover", "mutex", "waitgroup", "select",
    "variadic", "embedding", "receiver", "reflect", "unsafe", "cgo",
    "pgx", "redis", "migrate", "repository", "bcrypt", "argon2", "jwt",
)
FIBER_KEYWORDS = (
    "fiber", "middleware", "route", "ctx", "bind", "listen", "hook",
    "storage", "cors", "helmet", "logger", "recover", "session", "csrf",
    "cache", "limiter", "proxy", "websocket", "swagger", "rest api",
    "handler", "endpoint", "multipart", "sendfile",
)


def strip_md(s: str) -> str:
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.strip()


def filename_for(lesson: dict) -> str:
    parts = lesson["num"].split(".")
    mod_idx = int(parts[1])
    lesson_idx = int(parts[2])
    return f"{mod_idx:02d}-{lesson_idx:02d}-{lesson['slug']}.md"


def is_go_topic(title: str, bolum: str) -> bool:
    t = strip_md(title).lower()
    if bolum in ("01",):
        return True
    return any(k in t for k in GO_KEYWORDS)


def is_fiber_topic(title: str, bolum: str, modul: str) -> bool:
    t = strip_md(title).lower()
    if bolum in ("02", "03"):
        return True
    if bolum == "04" and any(k in t for k in FIBER_KEYWORDS):
        return True
    return any(k in t for k in FIBER_KEYWORDS)


def estimate_duration(level: str) -> str:
    if level == "🟢":
        return "~25 dk"
    if level == "🟡":
        return "~35 dk"
    return "~45 dk"


def go_code_sample(title: str, num: str) -> str:
    plain = strip_md(title)
    if "goroutine" in plain.lower() or num.startswith("1.6.1"):
        return """```go
package main

import (
    "fmt"
    "time"
)

func main() {
    go func() {
        fmt.Println("Arka planda çalışıyorum")
    }()
    time.Sleep(100 * time.Millisecond)
    fmt.Println("Ana program bitti")
}
```"""
    if "channel" in plain.lower() or num.startswith("1.6.2"):
        return """```go
ch := make(chan string)
go func() { ch <- "merhaba" }()
msg := <-ch
fmt.Println(msg)
```"""
    if "struct" in plain.lower():
        return """```go
type Kullanici struct {
    ID   int    `json:"id"`
    Ad   string `json:"ad"`
}

u := Kullanici{ID: 1, Ad: "Ayşe"}
fmt.Printf("%+v\\n", u)
```"""
    if "error" in plain.lower() or "hata" in plain.lower():
        return """```go
if err != nil {
    return fmt.Errorf("islem basarisiz: %w", err)
}
```"""
    if "json" in plain.lower():
        return """```go
type Yanit struct {
    Mesaj string `json:"mesaj"`
}
data, _ := json.Marshal(Yanit{Mesaj: "OK"})
fmt.Println(string(data))
```"""
    if "context" in plain.lower():
        return """```go
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
defer cancel()
// ctx ile iptal veya deadline yönet
_ = ctx
```"""
    return f"""```go
package main

import "fmt"

func main() {{
    // Ders {num}: {plain}
    fmt.Println("Ornek calisiyor")
}}
```"""


def fiber_code_sample(title: str, num: str) -> str:
    plain = strip_md(title)
    if "middleware" in plain.lower() or num.startswith("3."):
        return """```go
app := fiber.New()
app.Use(func(c fiber.Ctx) error {
    // istek öncesi işlem
    return c.Next()
})
app.Get("/", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"ok": true})
})
```"""
    if "bind" in plain.lower():
        return """```go
type OlusturIstek struct {
    Baslik string `json:"baslik" validate:"required"`
}

app.Post("/gorevler", func(c fiber.Ctx) error {
    var req OlusturIstek
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.Status(fiber.StatusCreated).JSON(req)
})
```"""
    return f"""```go
app := fiber.New()

app.Get("/health", func(c fiber.Ctx) error {{
    return c.JSON(fiber.Map{{"durum": "ok", "ders": "{num}"}})
}})

app.Listen(":3000")
```"""


def sql_code_sample(title: str) -> str:
    return """```go
rows, err := db.QueryContext(ctx, `
    SELECT id, ad FROM kullanicilar WHERE aktif = $1`, true)
if err != nil {
    return nil, fmt.Errorf("sorgu hatasi: %w", err)
}
defer rows.Close()
```"""


def build_nedir(lesson: dict) -> str:
    title = strip_md(lesson["title"])
    modul = lesson["modul"]
    bolum = lesson["bolum"]
    bolum_names = {
        "01": "Go 1.26.4 dil temelleri",
        "02": "Fiber v3 web framework",
        "03": "Fiber middleware ve güvenlik",
        "04": "REST API ve veritabanı geliştirme",
    }
    return (
        f"**{title}**, {modul} kapsamında {bolum_names[bolum]} eğitiminin "
        f"**{lesson['num']}** numaralı dersidir.\n\n"
        f"Bu derste kavramı günlük hayattan bir benzetmeyle tanıyacaksın: "
        f"Teknik terimleri önce basit dilde, sonra kod veya yapılandırma "
        f"örneğiyle pekiştireceğiz."
    )


def build_neden(lesson: dict) -> str:
    title = strip_md(lesson["title"])
    bolum = lesson["bolum"]
    contexts = {
        "01": "Go backend geliştirmede bu konu olmadan sonraki modüllerde takılırsın; "
        "özellikle API, eşzamanlılık ve hata yönetimi için temel oluşturur.",
        "02": "Fiber v3 ile üretim kalitesinde HTTP sunucusu yazmak için bu özelliği "
        "doğru yerde kullanman gerekir; yanlış kullanım performans ve güvenlik sorunu yaratır.",
        "03": "Gerçek API'lerde güvenlik, loglama, rate limit ve CORS gibi katmanlar "
        "olmadan uygulama internete açılamaz; middleware tam bu boşluğu doldurur.",
        "04": "TaskFlow benzeri projelerde katmanlı mimari, veritabanı ve kimlik doğrulama "
        "bir arada çalışır; bu ders o yapının tek bir parçasını netleştirir.",
    }
    return (
        f"**{title}** konusunu öğrenmek, {contexts[bolum]}\n\n"
        "Gerçek hayat senaryosu: Bir kullanıcı isteği geldiğinde sunucunun "
        "doğru davranması, hata mesajının anlaşılır olması ve sistemin "
        "ölçeklenebilir kalması bu bilgiye dayanır."
    )


def build_nasil(lesson: dict) -> str:
    title = strip_md(lesson["title"])
    bolum = lesson["bolum"]
    num = lesson["num"]
    parts = [
        f"### Adım adım\n\n"
        f"1. **{title}** kavramının tanımını oku.\n"
        f"2. Aşağıdaki minimal örneği `alistirmalar/` altında dene.\n"
        f"3. Örneği küçük değişikliklerle bozup hatayı gözlemle.\n"
        f"4. Düzelt ve tekrar çalıştır.\n",
    ]
    if is_fiber_topic(title, bolum, lesson["modul"]):
        parts.append("### Fiber / API örneği\n\n" + fiber_code_sample(title, num))
    elif "sql" in title.lower() or "postgresql" in title.lower() or "repository" in title.lower():
        parts.append("### Veritabanı örneği\n\n" + sql_code_sample(title))
    elif is_go_topic(title, bolum):
        parts.append("### Go örneği\n\n" + go_code_sample(title, num))
    else:
        parts.append(
            f"### Uygulama notları\n\n"
            f"- `{title}` için proje klasöründe küçük bir deneme dosyası oluştur.\n"
            f"- Resmi dokümantasyondaki ilgili bölümü EGITIM.md'deki "
            f"**{lesson['modul']}** modülüyle eşleştir.\n"
            f"- Her adımı terminal çıktısıyla doğrula."
        )
    return "\n".join(parts)


def build_dene(lesson: dict) -> str:
    title = strip_md(lesson["title"])
    return (
        f"1. `{lesson['num']}` numaralı ders konusu olan **{title}** için "
        f"`alistirmalar/ders-{lesson['num'].replace('.', '-')}` klasörü aç.\n"
        f"2. Minimal çalışan örneği yaz ve çalıştır.\n"
        f"3. Bilerek bir hata yap (yanlış import, eksik kontrol vb.), "
        f"çıktıyı kaydet.\n"
        f"4. Hatayı düzelt; ne öğrendiğini 3 cümleyle not al."
    )


def build_hatalar(lesson: dict) -> list[tuple[str, str]]:
    title = strip_md(lesson["title"])
    bolum = lesson["bolum"]
    generic = [
        ("Dokümantasyonu okumadan kopyala-yapıştır", "Önce bu dersin adımlarını uygula, sonra genişlet"),
        ("Hata mesajını okumadan tekrar dene", "Terminal çıktısındaki satır numarasına git"),
    ]
    specific: list[tuple[str, str]] = []
    if bolum == "01":
        specific = [
            (f"{title} konusunu atlayıp ilerlemek", "Her modül bir sonrakinin temeli; sırayı koru"),
            ("Go Playground yerine sadece izlemek", "Kodu kendin yaz; muscle memory oluşsun"),
        ]
    elif bolum == "02":
        specific = [
            ("v2 handler imzası kullanmak", "v3'te `func(c fiber.Ctx) error` kullan"),
            ("Listen'i goroutine içinde yanlış çağırmak", "Blocking davranışını anla; hook sırasına dikkat et"),
        ]
    elif bolum == "03":
        specific = [
            ("Middleware sırasını karıştırmak", "Logger → Recover → Auth → Handler sırasını koru"),
            ("Auth middleware'i route'tan sonra koymak", "Koruma middleware'i handler'dan önce olmalı"),
        ]
    else:
        specific = [
            ("Tüm mantığı handler'a yazmak", "handler → service → repository katmanına ayır"),
            ("SQL'i string birleştirerek yazmak", "Parametreli sorgu kullan; SQL injection riskinden kaçın"),
        ]
    return (specific + generic)[:4]


def build_quiz(lesson: dict) -> list[tuple[str, str]]:
    title = strip_md(lesson["title"])
    num = lesson["num"]
    return [
        (f"**{title}** dersinin ana amacı nedir?", "Kavramı anlamak ve pratikte uygulayabilmek."),
        (f"Ders {num} hangi modüle aittir?", lesson["modul"]),
        (
            "Bu konuyu öğrenmeden sonraki derse geçmek neden risklidir?",
            "Sonraki konular önceki bilgiyi varsayar; boşluk birikir.",
        ),
    ]


def build_odev(lesson: dict) -> str:
    title = strip_md(lesson["title"])
    return (
        f"**{title}** konusunu kullanarak küçük bir alıştırma yap:\n\n"
        f"- Konuyu özetleyen 5 maddelik not yaz.\n"
        f"- Çalışan minimal örnek (veya middleware/route yapılandırması) ekle.\n"
        f"- Bir edge case düşün (boş girdi, timeout, yetkisiz erişim) ve "
        f"nasıl ele aldığını 2 cümleyle açıkla.\n"
        f"- Değişiklikleri git commit mesajında `ders {lesson['num']}` ifadesiyle kaydet."
    )


def render_lesson(lesson: dict, next_lesson: dict | None) -> str:
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in build_hatalar(lesson))
    quiz = build_quiz(lesson)
    quiz_items = "\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_ans = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))
    if next_lesson:
        next_file = filename_for(next_lesson)
        next_line = f"→ [Ders {next_lesson['num']} — {strip_md(next_lesson['title'])}]({next_file})"
    else:
        next_line = "→ İlgili bölüm README dosyasına dön."

    return f"""# Ders {lesson["num"]} — {strip_md(lesson["title"])}

{lesson["level"]} **Seviye** | **Süre:** {estimate_duration(lesson["level"])} | **Modül:** {lesson["modul"]}

## 1. Bu Nedir?

{build_nedir(lesson)}

## 2. Neden Lazım?

{build_neden(lesson)}

## 3. Nasıl Yapılır?

{build_nasil(lesson)}

## 4. Dene

{build_dene(lesson)}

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

{build_odev(lesson)}

## Sonraki Ders

{next_line}
{SIGNATURE}"""


def write_readme(bolum: str, lessons: list[dict]) -> None:
    folder = EGITIM / f"bolum-{bolum}"
    folder.mkdir(parents=True, exist_ok=True)
    bolum_titles = {
        "01": "Bölüm 1 — Go 1.26.4: Sıfırdan Uzmanlığa",
        "02": "Bölüm 2 — Fiber v3: İlk Adımdan İleri API'ye",
        "03": "Bölüm 3 — Middleware ve Güvenlik",
        "04": "Bölüm 4 — API Geliştirme ve Veritabanı",
    }
    lines = [
        f"# {bolum_titles[bolum]}",
        "",
        f"Toplam **{len(lessons)}** ders. Sırayla ilerle.",
        "",
        "| # | Ders | Dosya | Seviye | Modül |",
        "|---|------|-------|--------|-------|",
    ]
    for les in lessons:
        fn = filename_for(les)
        lines.append(
            f"| {les['num']} | {strip_md(les['title'])} | "
            f"[{fn}]({fn}) | {les['level']} | {les['modul']} |"
        )
    lines.append("")
    lines.append(
        "← [Eğitim ana sayfa](../README.md) · "
        "[EGITIM.md](../../EGITIM.md)"
    )
    lines.append(SIGNATURE.strip())
    (folder / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    generated = 0
    skipped = 0
    by_bolum: dict[str, list[dict]] = {}
    for les in CURRICULUM:
        by_bolum.setdefault(les["bolum"], []).append(les)

    for bolum, lessons in sorted(by_bolum.items()):
        folder = EGITIM / f"bolum-{bolum}"
        folder.mkdir(parents=True, exist_ok=True)
        for i, les in enumerate(lessons):
            path = folder / filename_for(les)
            if path.exists() and path.stat().st_size > 500:
                skipped += 1
                continue
            nxt = lessons[i + 1] if i + 1 < len(lessons) else None
            content = render_lesson(les, nxt)
            path.write_text(content, encoding="utf-8")
            generated += 1
            print(f"  wrote {path.relative_to(ROOT)}")
        write_readme(bolum, lessons)

    print(f"\nOluşturulan: {generated}, atlanan (>500 bayt): {skipped}, toplam müfredat: {len(CURRICULUM)}")
    return generated


if __name__ == "__main__":
    raise SystemExit(main())
