#!/usr/bin/env python3
"""Bölüm 3 — 48 ders dosyasını üretir (Fiber v3, Türkçe)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "egitim" / "bolum-03"

SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)


def L(
    filename: str,
    num: str,
    title: str,
    level: str,
    modul: str,
    sure: str,
    prereq: str,
    nedir: str,
    neden: str,
    nasil: str,
    dene: str,
    hatalar: list[tuple[str, str]],
    quiz: list[tuple[str, str]],
    odev: str,
    next_file: str | None,
    next_title: str | None,
) -> tuple[str, str]:
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in hatalar)
    quiz_q = "\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_a = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))
    nxt = (
        f"→ [Ders {next_title}]({next_file})"
        if next_file and next_title
        else "→ [Bölüm 4 README](../bolum-04/README.md)"
    )
    body = f"""# Ders {num} — {title}

{level} **Seviye** | **Süre:** {sure} | **Modül:** {modul} | **Ön koşul:** {prereq}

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
    return filename, body


def cfg_table(rows: list[tuple[str, str, str]]) -> str:
    lines = ["| Alan | Tip / Açıklama | Varsayılan |", "|------|----------------|------------|"]
    for a, b, c in rows:
        lines.append(f"| `{a}` | {b} | {c} |")
    return "\n".join(lines)


def mw_block(
    pkg: str,
    mw: str,
    example: str,
    config_rows: list[tuple[str, str, str]],
    extra: str = "",
) -> str:
    tbl = cfg_table(config_rows)
    return f"""### Kurulum

```bash
go get {pkg}
```

### Minimal örnek (Fiber v3)

```go
{example}
```

### Yapılandırma seçenekleri (docs)

{tbl}
{extra}"""


# ─── Ders tanımları ───────────────────────────────────────────────
LESSONS: list[dict] = []

# ── Modül 3.1 ──
LESSONS += [
    dict(
        filename="01-01-middleware-kavrami-araya-giren-fonksiyon-analojisi.md",
        num="3.1.1",
        title='Middleware kavramı — "araya giren fonksiyon" analojisi',
        level="🟢",
        modul="Modül 3.1",
        sure="~25 dk",
        prereq="Bölüm 2 (Fiber temelleri)",
        nedir="""**Middleware**, HTTP isteği ile route handler arasına yerleşen fonksiyondur.

Günlük hayat analojisi:

> Havaalanında uçuştan önce **güvenlik → bilet kontrol → kapı** sırası vardır.  
> Her istasyon bir middleware gibidir; yolcu (istek) sonraki adıma ancak o istasyondan geçince devam eder.

Fiber v3'te middleware imzası:

```go
func(c fiber.Ctx) error {
    // istek öncesi iş
    err := c.Next() // sonraki middleware veya handler
    // istek sonrası iş
    return err
}
```""",
        neden="""Loglama, panic kurtarma, kimlik doğrulama ve CORS gibi **çapraz kesen** ihtiyaçları her handler'a kopyalamak yerine tek yerde toplarsın.

Middleware olmadan:
- Her endpoint'te aynı auth kodu tekrarlanır
- Panic bir endpoint'i tüm sunucuyu düşürür
- İstek izleme (request ID) tutarsız kalır""",
        nasil="""```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
)

func RequestTimer() fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        log.Printf("%s %s → %v", c.Method(), c.Path(), time.Since(start))
        return err
    }
}

func main() {
    app := fiber.New()
    app.Use(RequestTimer()) // global middleware
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba")
    })
    log.Fatal(app.Listen(":3000"))
}
```

**Akış:** İstek → Middleware₁ → Middleware₂ → Handler → (geri dönüş) → Middleware₂ → Middleware₁ → Yanıt.""",
        dene="1. Yukarıdaki kodu `alistirmalar/ders-3-1-1/main.go` olarak kaydet.\n2. `go run .` ile çalıştır; terminalde süre logunu gör.\n3. Middleware'i kaldırıp farkı gözlemle.",
        hatalar=[
            ("Handler'dan önce `c.Next()` çağırmamak", "Middleware zincirini kırmadan `return c.Next()` kullan"),
            ("Middleware'i route'tan sonra tanımlamak", "`app.Use()` ve route kayıtlarının sırasına dikkat et"),
            ("v2 imzası `*fiber.Ctx` kullanmak", "v3'te `fiber.Ctx` interface ve `error` dönüşü zorunlu"),
        ],
        quiz=[
            ("Middleware ne zaman çalışır?", "Handler'dan önce (ve `c.Next()` sonrası isteğe bağlı olarak sonra)"),
            ("`c.Next()` ne yapar?", "Zincirdeki bir sonraki middleware veya handler'a geçer"),
            ("Middleware neden handler'dan ayrıdır?", "Tekrar kullanılabilir çapraz kesen mantık için"),
        ],
        odev="3 middleware'lik zincir çiz (Logger → Auth → Handler). Kağıda hangisinin ne zaman çalıştığını ok ile göster.",
        next_file="01-02-c-next-zinciri-devam-ettir.md",
        next_title="3.1.2",
    ),
    dict(
        filename="01-02-c-next-zinciri-devam-ettir.md",
        num="3.1.2",
        title="`c.Next()` — zinciri devam ettir",
        level="🟢",
        modul="Modül 3.1",
        sure="~20 dk",
        prereq="Ders 3.1.1",
        nedir="""**`c.Next()`**, middleware zincirinde bir sonraki halkaya geçiş anahtarıdır.

Analoji: Güvenlikten geçmeden uçağa binemezsin. `c.Next()` = "sıradaki kontrol noktasına git".""",
        neden="""`c.Next()` çağırmazsan handler **hiç çalışmaz** — istek boşta kalır veya yanıt dönmez.

Ayrıca `c.Next()` **dönen hatayı** middleware'e geri taşır; loglama ve recover middleware'leri bu hatayı yakalar.""",
        nasil="""```go
app.Use(func(c fiber.Ctx) error {
    log.Println("→ önce")
    err := c.Next()
    log.Println("← sonra, status:", c.Response().StatusCode())
    return err // hatayı yukarı ilet
})

app.Get("/fail", func(c fiber.Ctx) error {
    return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
})
```

| Durum | Davranış |
|-------|----------|
| `return c.Next()` | Zincir devam eder |
| `return nil` (Next yok) | Handler atlanır |
| `return err` | Hata yukarı taşınır; ErrorHandler devreye girer |""",
        dene="1. `/fail` endpoint'ine istek at; 'önce' ve 'sonra' loglarının sırasını not et.\n2. `c.Next()` satırını yorum satırı yap; handler'ın çalışmadığını doğrula.",
        hatalar=[
            ("`c.Next()` sonucunu yok saymak", "`err := c.Next()` ile hatayı kontrol et veya ilet"),
            ("Erken `return nil` ile zinciri kesmek", "Auth middleware'de yetkisiz kullanıcıya `c.Next()` çağırma"),
            ("Birden fazla `c.Next()` çağırmak", "Her middleware'de en fazla bir kez çağır"),
        ],
        quiz=[
            ("Handler çalışması için ne gerekli?", "Middleware zincirinde `c.Next()` ile devam"),
            ("`c.Next()` hata döndürürse ne olur?", "Middleware o hatayı `return` ile iletebilir"),
            ("İstek sonrası kod ne zaman çalışır?", "`c.Next()` döndükten sonra"),
        ],
        odev="İki middleware yaz: biri istek süresini ölçsün, diğeri status 500 ise ek log bassın. Sırayı değiştirip çıktı farkını kaydet.",
        next_file="01-03-global-grup-ve-route-bazli-middleware.md",
        next_title="3.1.3",
    ),
    dict(
        filename="01-03-global-grup-ve-route-bazli-middleware.md",
        num="3.1.3",
        title="Global, grup ve route bazlı middleware",
        level="🟢",
        modul="Modül 3.1",
        sure="~30 dk",
        prereq="Ders 3.1.2",
        nedir="""Middleware üç seviyede uygulanabilir:

| Seviye | API | Kapsam |
|--------|-----|--------|
| **Global** | `app.Use(mw)` | Tüm route'lar |
| **Grup** | `app.Group("/api", mw)` | Prefix altındaki route'lar |
| **Route** | `app.Get("/x", mw, handler)` | Tek endpoint |""",
        neden="""Tüm endpoint'lere logger koyarsın; admin paneline ekstra auth koyarsın; tek bir upload route'una boyut limiti koyarsın — **gereksiz tekrar olmadan** hedefli koruma sağlarsın.""",
        nasil="""```go
app := fiber.New()

app.Use(func(c fiber.Ctx) error { // global
    log.Println("[global]", c.Path())
    return c.Next()
})

api := app.Group("/api", func(c fiber.Ctx) error { // grup
    c.Locals("scope", "api")
    return c.Next()
})

api.Get("/public", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"scope": c.Locals("scope")})
})

app.Get("/admin", func(c fiber.Ctx) error { // route bazlı auth
    return c.Next()
}, func(c fiber.Ctx) error {
    return c.SendString("admin")
})
```""",
        dene="1. `/`, `/api/public`, `/admin` için log çıktısını karşılaştır.\n2. Grup middleware'ini kaldır; `scope` değerinin kaybolduğunu gör.",
        hatalar=[
            ("Auth'u global yapıp public route'u unutmak", "Public route'ları auth'suz grupta tut"),
            ("Grup prefix'ini middleware'den sonra eklemek", "`Group(prefix, mw...)` sırasını doğru kur"),
            ("Route middleware sırasını ters koymak", "Soldan sağa: mw → mw → handler"),
        ],
        quiz=[
            ("`app.Group` ne sağlar?", "Prefix + ortak middleware"),
            ("Global middleware hangi route'lara uygulanır?", "Kayıt sırasından sonraki tüm route'lara"),
            ("Route bazlı middleware ne zaman kullanılır?", "Tek endpoint'e özel kural gerektiğinde"),
        ],
        odev="`/api/v1` (public) ve `/api/admin` (korumalı) olacak şekilde iki grup oluştur. Admin grubuna basit API key middleware ekle.",
        next_file="01-04-middleware-siralamasi-neden-onemli-logger-auth-handler.md",
        next_title="3.1.4",
    ),
    dict(
        filename="01-04-middleware-siralamasi-neden-onemli-logger-auth-handler.md",
        num="3.1.4",
        title="Middleware sıralaması — neden önemli? (Logger → Auth → Handler)",
        level="🟢",
        modul="Modül 3.1",
        sure="~25 dk",
        prereq="Ders 3.1.3",
        nedir="""Middleware **kayıt sırası** = çalışma sırası. İlk eklenen, istekte **en dış** katmandır.

Önerilen üretim sırası:

```
Logger → Recover → RequestID → CORS → Auth → Limiter → Handler
```""",
        neden="""Yanlış sıra gerçek sorun üretir:
- **Auth, Logger'dan önce:** Yetkisiz istekler loglanmaz
- **Recover, Logger'dan sonra:** Panic logu eksik kalır
- **CORS, Auth'dan sonra:** Preflight (OPTIONS) auth'a takılır""",
        nasil="""```go
import (
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/logger"
    "github.com/gofiber/fiber/v3/middleware/recover"
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

app := fiber.New()
app.Use(recover.New())   // panic yakalama — erken
app.Use(requestid.New())
app.Use(logger.New())    // tüm istekleri gör
// app.Use(jwt veya keyauth...) // auth
app.Get("/api/data", handler)
```

**Kural:** Observability (log, trace, request ID) **auth'dan önce**; iş mantığı **en sonda**.""",
        dene="1. Logger ile Recover sırasını değiştir; panic atan route'ta log farkını gözlemle.\n2. Doğru sırayı not defterine yaz.",
        hatalar=[
            ("Logger'ı en sona koymak", "Logger'ı route'lardan hemen önce ama recover'dan sonra koy"),
            ("OPTIONS isteğini auth'a zorlamak", "CORS'u auth'dan önce veya auth'da OPTIONS muaf tut"),
            ("Middleware sırasını dokümante etmemek", "README'de sırayı sabitle"),
        ],
        quiz=[
            ("Recover neden Logger'a yakın olmalı?", "Panic sonrası düzgün yanıt ve log için"),
            ("CORS neden auth'dan önce?", "Preflight OPTIONS auth gerektirmez"),
            ("İlk `app.Use` ne yapar?", "En dış middleware olur"),
        ],
        odev="5 middleware'lik doğru sıra listesi oluştur; her birinin neden o sırada olduğunu 1 cümleyle açıkla.",
        next_file="01-05-ozel-middleware-yazma-adim-adim.md",
        next_title="3.1.5",
    ),
    dict(
        filename="01-05-ozel-middleware-yazma-adim-adim.md",
        num="3.1.5",
        title="Özel middleware yazma — adım adım",
        level="🟢",
        modul="Modül 3.1",
        sure="~35 dk",
        prereq="Ders 3.1.4",
        nedir="""Hazır middleware yetmediğinde **factory fonksiyon** yazarsın:

```go
func MyMiddleware(cfg Config) fiber.Handler {
    return func(c fiber.Ctx) error {
        // ...
        return c.Next()
    }
}
```

Bu desen Fiber'ın kendi middleware'leriyle (`logger.New`, `recover.New`) aynıdır.""",
        neden="""Tenant ID, feature flag, özel header doğrulama gibi **iş kuralları** hazır pakette yoktur. Özel middleware ile domain mantığını HTTP katmanına temiz eklersin.""",
        nasil="""```go
type TenantConfig struct {
    Header string
}

func Tenant(cfg TenantConfig) fiber.Handler {
    if cfg.Header == "" {
        cfg.Header = "X-Tenant-ID"
    }
    return func(c fiber.Ctx) error {
        tenant := c.Get(cfg.Header)
        if tenant == "" {
            return fiber.NewError(fiber.StatusBadRequest, "tenant gerekli")
        }
        c.Locals("tenant", tenant)
        return c.Next()
    }
}

// kullanım
app.Use(Tenant(TenantConfig{Header: "X-Tenant-ID"}))
app.Get("/", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"tenant": c.Locals("tenant")})
})
```""",
        dene="1. Tenant middleware'i yaz ve test et.\n2. Header eksik istekte 400 döndüğünü doğrula.",
        hatalar=[
            ("Config varsayılanlarını atlamak", "`configDefault` benzeri boş alanları doldur"),
            ("Global state kullanmak", "Her istek için `c.Locals` veya context kullan"),
            ("Test etmeden prod'a almak", "`app.Test()` ile middleware'i izole test et"),
        ],
        quiz=[
            ("Factory neden `fiber.Handler` döndürür?", "Fiber `Use()` bu tipi bekler"),
            ("Config struct ne işe yarar?", "Middleware davranışını parametreleştirir"),
            ("Hata ne zaman döndürülür?", "Zinciri kesmek gerektiğinde `return err`"),
        ],
        odev="Rate limit değil, **istek sayacı** middleware'i yaz: her path için `c.Locals` ile sayaç tut, response header'a `X-Count` ekle.",
        next_file="01-06-middleware-den-veri-okuma-c-locals-pattern.md",
        next_title="3.1.6",
    ),
    dict(
        filename="01-06-middleware-den-veri-okuma-c-locals-pattern.md",
        num="3.1.6",
        title="Middleware'den veri okuma — `c.Locals()` pattern",
        level="🟢",
        modul="Modül 3.1",
        sure="~25 dk",
        prereq="Ders 3.1.5",
        nedir="""**`c.Locals(key, value)`**, istek kapsamında geçici veri taşır — auth middleware kullanıcı ID'sini yazar, handler okur.

Analoji: Yolcu bilekliği (request scope); uçuş bitince silinir.""",
        neden="""Handler imzasını şişirmeden middleware → handler veri aktarımı sağlar. Global değişken kullanmak eşzamanlı isteklerde **race condition** üretir.""",
        nasil="""```go
func Auth() fiber.Handler {
    return func(c fiber.Ctx) error {
        token := c.Get("Authorization")
        if token == "" {
            return fiber.NewError(fiber.StatusUnauthorized, "token yok")
        }
        c.Locals("userID", int64(42))
        return c.Next()
    }
}

app.Use(Auth())
app.Get("/me", func(c fiber.Ctx) error {
    uid, ok := c.Locals("userID").(int64)
    if !ok {
        return fiber.NewError(fiber.StatusInternalServerError, "userID yok")
    }
    return c.JSON(fiber.Map{"user_id": uid})
})
```

**Tip güvenliği:** Type assertion (`.(int64)`) veya v3 `fiber.ValueFromContext` kullan.""",
        dene="1. Auth middleware olmadan `/me` çağır — 401 bekle.\n2. `userID`'yi string olarak yazıp okurken tip hatasını gözlemle.",
        hatalar=[
            ("Global map'te user saklamak", "`c.Locals` kullan — istek bazlı"),
            ("Key isimlerini dağınık tutmak", 'Sabitler: const UserIDKey = "userID"'),
            ("Type assertion kontrolsüz", "`ok` ile kontrol et"),
        ],
        quiz=[
            ("`c.Locals` ne kadar yaşar?", "Tek HTTP isteği boyunca"),
            ("Neden global değişken kötü?", "Eşzamanlı istekler birbirinin verisini ezer"),
            ("Auth middleware ne yazar?", "Genelde user ID, rol, tenant"),
        ],
        odev="Auth middleware `role` locals'a yazsın; handler sadece `admin` rolüne 200 dönsün.",
        next_file="01-07-v3-te-middleware-verisine-erisim-degisikligi.md",
        next_title="3.1.7",
    ),
    dict(
        filename="01-07-v3-te-middleware-verisine-erisim-degisikligi.md",
        num="3.1.7",
        title="v3'te middleware verisine erişim değişikliği",
        level="🟢",
        modul="Modül 3.1",
        sure="~30 dk",
        prereq="Ders 3.1.6",
        nedir="""Fiber v3, middleware verisini taşımak için **`fiber.StoreInContext` / `fiber.ValueFromContext`** generic API'sini önerir. `c.Locals` hâlâ çalışır; v3'te tip güvenli context anahtarları tercih edilir.

| v2 alışkanlık | v3 öneri |
|---------------|----------|
| `c.Locals("key")` | Typed context key + `ValueFromContext[T]` |
| `*fiber.Ctx` | `fiber.Ctx` interface |
| Handler'da `return` yok | `return c.JSON(...)` — `error` zorunlu |""",
        neden="""Generic context API derleme zamanında tip hatası yakalar. Logger middleware `${locals:...}` tag'leri ve `log.WithContext` ile aynı veriye erişir — tutarlı observability sağlar.""",
        nasil="""```go
type userIDKey struct{}

func AuthV3() fiber.Handler {
    return func(c fiber.Ctx) error {
        fiber.StoreInContext(c, userIDKey{}, int64(99))
        return c.Next()
    }
}

app.Use(AuthV3())
app.Get("/profile", func(c fiber.Ctx) error {
    id, err := fiber.ValueFromContext[int64](c, userIDKey{})
    if err != nil {
        return fiber.NewError(fiber.StatusUnauthorized, "giriş gerekli")
    }
    return c.JSON(fiber.Map{"id": id})
})
```

Logger tag örneği: `Format: "${locals:userID} ${method} ${path}\\n"` (middleware önce `c.Locals("userID", id)` set etmeli).""",
        dene="1. Aynı veriyi `Locals` ve `StoreInContext` ile taşı; ikisini karşılaştır.\n2. Yanlış tip ile `ValueFromContext` çağır — hatayı oku.",
        hatalar=[
            ("v2 pointer handler kullanmak", "`func(c fiber.Ctx) error` imzasına geç"),
            ("Context key olarak string", "Boş struct key kullan — çakışma olmaz"),
            ("Middleware verisini loglamadan auth", "RequestID ve user context'i logger'dan önce hazırla"),
        ],
        quiz=[
            ("`StoreInContext` avantajı?", "Tip güvenli, private key ile veri taşıma"),
            ("v3 handler neden `error` döner?", "Merkezi hata yönetimi için"),
            ("Logger `${locals:x}` ne zaman çalışır?", "Middleware önce `c.Locals(\"x\", ...)` set ettiğinde"),
        ],
        odev="Typed key ile tenant middleware yaz; handler ve logger formatında tenant ID görünsün.",
        next_file="02-01-logger.md",
        next_title="3.2.1",
    ),
]

# ── Modül 3.2 — core middleware ──
MW_32 = [
    ("02-01-logger.md", "3.2.1", "Logger", "logger", "github.com/gofiber/fiber/v3/middleware/logger"),
    ("02-02-recover.md", "3.2.2", "Recover", "recover", "github.com/gofiber/fiber/v3/middleware/recover"),
    ("02-03-requestid.md", "3.2.3", "RequestID", "requestid", "github.com/gofiber/fiber/v3/middleware/requestid"),
    ("02-04-responsetime.md", "3.2.4", "ResponseTime", "responsetime", "github.com/gofiber/fiber/v3/middleware/responsetime"),
    ("02-05-cors.md", "3.2.5", "CORS", "cors", "github.com/gofiber/fiber/v3/middleware/cors"),
    ("02-06-helmet.md", "3.2.6", "Helmet", "helmet", "github.com/gofiber/fiber/v3/middleware/helmet"),
    ("02-07-compress.md", "3.2.7", "Compress", "compress", "github.com/gofiber/fiber/v3/middleware/compress"),
    ("02-08-etag.md", "3.2.8", "ETag", "etag", "github.com/gofiber/fiber/v3/middleware/etag"),
    ("02-09-favicon.md", "3.2.9", "Favicon", "favicon", "github.com/gofiber/fiber/v3/middleware/favicon"),
    ("02-10-envvar.md", "3.2.10", "EnvVar", "envvar", "github.com/gofiber/fiber/v3/middleware/envvar"),
    ("02-11-redirect.md", "3.2.11", "Redirect", "redirect", "github.com/gofiber/fiber/v3/middleware/redirect"),
    ("02-12-pprof.md", "3.2.12", "Pprof", "pprof", "github.com/gofiber/fiber/v3/middleware/pprof"),
]

LOGGER_EXAMPLE = r'''package main

import (
    "log"

    "github.com/gofiber/contrib/fiberzap/v2"
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/log"
    "github.com/gofiber/fiber/v3/middleware/logger"
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

func main() {
    app := fiber.New()

    // Request ID — logger tag ${requestid} için önce kaydet
    app.Use(requestid.New())

    // DefaultFormat (varsayılan)
    app.Use(logger.New())

    // CommonFormat (Apache CLF)
    app.Use(logger.New(logger.Config{Format: logger.CommonFormat}))

    // JSON format + health check loglama atlama (Skip)
    app.Use(logger.New(logger.Config{
        Format: logger.JSONFormat,
        Skip: func(c fiber.Ctx) bool {
            return c.Path() == "/health"
        },
    }))

    // CombinedFormat + renk zorla (ForceColors)
    app.Use(logger.New(logger.Config{
        Format:      logger.CombinedFormat,
        ForceColors: true,
    }))

    // AllLogger (Zap) + LoggerToWriter — fiber/v3/log arayüzü
    zap := fiberzap.NewLogger(fiberzap.LoggerConfig{
        ExtraKeys: []string{"request_id"},
    })
    log.SetLogger(zap)
    app.Use(logger.New(logger.Config{
        Stream: logger.LoggerToWriter(zap, log.LevelInfo),
        Format: "${requestid} ${status} ${method} ${path}\n",
    }))

    app.Get("/health", func(c fiber.Ctx) error {
        return c.SendStatus(fiber.StatusOK)
    })
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba")
    })
    log.Fatal(app.Listen(":3000"))
}'''

MW_CONTENT = {
    "logger": dict(
        nedir="**Logger middleware**, her HTTP isteğinin method, path, status, latency gibi alanlarını access log olarak yazar.",
        neden="Üretimde sorun giderme, SLA takibi ve güvenlik denetimi için **istek izi** şarttır. Logger genelde stack'in en üst katmanlarındadır.",
        example=LOGGER_EXAMPLE,
        config=[
            ("Next", "Middleware'i tamamen atla", "`nil`"),
            ("Skip", "Log yazmayı atla (handler yine çalışır)", "`nil`"),
            ("Format", "Log şablonu; `DefaultFormat`, `CommonFormat`, `CombinedFormat`, `JSONFormat`, `ECSFormat`", "DefaultFormat"),
            ("Stream", "Log hedefi (`io.Writer`)", "os.Stdout"),
            ("TimeFormat", "Zaman formatı", "15:04:05"),
            ("TimeZone", "Saat dilimi", "Local"),
            ("TimeInterval", "Zaman damgası yenileme aralığı", "500ms"),
            ("DisableColors", "Renkleri kapat", "false"),
            ("ForceColors", "Terminal değilken de renk", "false"),
            ("Done", "Log yazıldıktan sonra callback", "`nil`"),
            ("CustomTags", "Özel `${tag}` fonksiyonları", "`nil`"),
            ("LoggerFunc", "Özel log render fonksiyonu", "defaultLoggerInstance"),
        ],
        extra="\n**AllLogger:** `github.com/gofiber/fiber/v3/log` paketindeki arayüz; `log.SetLogger(zap)` ve `logger.LoggerToWriter(zap, level)` ile middleware'e bağlanır.",
        dene="1. `Skip` ile `/health` loglanmadığını doğrula.\n2. `JSONFormat` çıktısını jq ile oku.\n3. `CombinedFormat` ile referer/UA alanlarını test et.",
        hatalar=[
            ("Logger'ı route'lardan sonra kaydetmek", "Route'lardan **önce** `app.Use(logger.New())`"),
            ("requestid'den sonra logger", "`requestid` önce, `${requestid}` tag'i için"),
            ("Generic empty middleware kullanmak", "`logger.New(logger.Config{...})` kullan"),
        ],
        quiz=[
            ("`Skip` ile `Next` farkı?", "Skip log yazmaz; Next middleware'i tamamen atlar"),
            ("`JSONFormat` ne sağlar?", "Yapılandırılmış log satırları"),
            ("AllLogger ne işe yarar?", "Zap/Zerolog gibi logları Fiber ile entegre eder"),
        ],
        odev="ECS format + dosyaya `Stream` + `/metrics` için `Skip` kombinasyonunu kur.",
    ),
    "recover": dict(
        nedir="**Recover**, handler veya middleware'deki **panic**'i yakalar; sunucunun çökmesini engeller.",
        neden="Beklenmeyen nil pointer veya index hatası tüm process'i düşürür. Recover 500 döndürür, process ayakta kalır.",
        example=r'''package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/recover"
)

func main() {
    app := fiber.New()
    app.Use(recover.New(recover.Config{
        EnableStackTrace: true,
    }))
    app.Get("/panic", func(c fiber.Ctx) error {
        panic("bilerek")
    })
    log.Fatal(app.Listen(":3000"))
}''',
        config=[
            ("Next", "Middleware'i atla", "`nil`"),
            ("EnableStackTrace", "Stack trace logla", "false"),
            ("PanicHandler", "Panic sonrası yanıt", "DefaultPanicHandler"),
            ("StackTraceHandler", "Stack trace yazıcı", "defaultStackTraceHandler"),
        ],
        dene="`/panic` çağır; 500 yanıt ve stack trace logunu gör.",
        hatalar=[("Recover olmadan prod", "Her zaman en üstte recover"), ("Panic'i normal akış sanmak", "Hata için `return err` kullan")],
        quiz=[("Recover ne yakalar?", "panic"), ("Stack trace ne zaman açılır?", "EnableStackTrace: true")],
        odev="Özel PanicHandler ile JSON hata gövdesi dön.",
    ),
    "requestid": dict(
        nedir="**RequestID**, her isteğe benzersiz ID atar; `X-Request-ID` header ve logger tag `${requestid}`.",
        neden="Dağıtık sistemde log, trace ve destek ticket'larını **tek ID** ile eşleştirirsin.",
        example=r'''app.Use(requestid.New(requestid.Config{
    Header: "X-Request-ID",
    ContextKey: "requestid",
}))
app.Use(logger.New(logger.Config{
    Format: "${requestid} ${status} ${method} ${path}\n",
}))''',
        config=[
            ("Next", "Atla", "`nil`"),
            ("Header", "Response header adı", "X-Request-ID"),
            ("Generator", "ID üreteci", "uuid"),
            ("ContextKey", "Locals/context anahtarı", "requestid"),
        ],
        dene="İstek at; response header'da X-Request-ID olduğunu doğrula.",
        hatalar=[("Logger önce requestid sonra", "Sırayı düzelt"), ("Client ID'yi doğrulamadan kabul", "Generator veya validation kullan")],
        quiz=[("Tag adı?", "${requestid}"), ("Header?", "X-Request-ID")],
        odev="Gelen istekte geçerli UUID varsa onu kullan, yoksa üret.",
    ),
    "responsetime": dict(
        nedir="**ResponseTime**, yanıta `X-Response-Time` header ekler — istemci ve CDN gecikmesini görür.",
        neden="Performans regresyonunu header seviyesinde hızlı tespit edersin.",
        example=r'''app.Use(responsetime.New(responsetime.Config{
    Header: "X-Response-Time",
}))''',
        config=[("Next", "Atla", "`nil`"), ("Header", "Header adı", "X-Response-Time")],
        dene="curl -I ile header değerini oku.",
        hatalar=[("Logger latency ile karıştırmak", "Biri header biri log")],
        quiz=[("Hangi header?", "X-Response-Time")],
        odev="Yavaş route'ta değerin arttığını göster.",
    ),
    "cors": dict(
        nedir="**CORS**, tarayıcının farklı origin'den API çağırmasına izin veren HTTP header'larını ekler.",
        neden="SPA (React/Vue) backend'e farklı porttan istek atar; CORS olmadan tarayıcı engeller.",
        example=r'''app.Use(cors.New(cors.Config{
    AllowOrigins: []string{"https://app.example.com"},
    AllowMethods: []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
    AllowHeaders: []string{"Origin", "Content-Type", "Authorization"},
    AllowCredentials: true,
})))''',
        config=[
            ("AllowOrigins", "İzinli origin listesi", "*"),
            ("AllowMethods", "İzinli methodlar", "GET,POST,HEAD,PUT,DELETE,PATCH"),
            ("AllowHeaders", "İzinli header'lar", ""),
            ("AllowCredentials", "Cookie/credential", "false"),
            ("ExposeHeaders", "İstemciye açılan header'lar", ""),
            ("MaxAge", "Preflight cache süresi", "0"),
        ],
        dene="Farklı origin'den fetch dene; preflight OPTIONS'ı Network sekmesinde izle.",
        hatalar=[("AllowOrigins: * + credentials", "Spesifik origin kullan"), ("Auth'dan önce CORS yok", "CORS'u auth'dan önce koy")],
        quiz=[("Preflight hangi method?", "OPTIONS"), ("AllowCredentials ne?", "Cookie gönderimine izin")],
        odev="Sadece `/api` grubuna CORS uygula.",
    ),
    "helmet": dict(
        nedir="**Helmet**, XSS, clickjacking, MIME sniffing gibi saldırılara karşı güvenlik HTTP header'ları set eder.",
        neden="Varsayılan Fiber yanıtı minimal header ile gelir; Helmet OWASP önerilerini otomatik uygular.",
        example=r'''app.Use(helmet.New()) // varsayılan güvenlik header'ları''',
        config=[
            ("XSSProtection", "X-XSS-Protection", "0"),
            ("ContentTypeNosniff", "X-Content-Type-Options", "nosniff"),
            ("XFrameOptions", "X-Frame-Options", "SAMEORIGIN"),
            ("ReferrerPolicy", "Referrer-Policy", "no-referrer"),
            ("CrossOriginEmbedderPolicy", "COEP", "require-corp"),
            ("CrossOriginOpenerPolicy", "COOP", "same-origin"),
            ("CrossOriginResourcePolicy", "CORP", "same-origin"),
            ("OriginAgentCluster", "Origin-Agent-Cluster", "?1"),
            ("XDNSPrefetchControl", "X-DNS-Prefetch-Control", "off"),
            ("XDownloadOptions", "X-Download-Options", "noopen"),
            ("XPermittedCrossDomainPolicies", "X-Permitted-Cross-Domain-Policies", "none"),
        ],
        dene="curl -I ile gelen güvenlik header'larını listele.",
        hatalar=[("API'de gereksiz katı COEP", "Embed ihtiyacına göre gevşet"), ("Helmet'i unutmak", "Prod'da varsayılan ekle")],
        quiz=[("X-Frame-Options ne?", "Clickjacking koruması")],
        odev="Sadece admin HTML sayfasına Helmet uygula.",
    ),
    "compress": dict(
        nedir="**Compress**, yanıt gövdesini gzip/deflate/brotli ile sıkıştırır.",
        neden="JSON/HTML boyutu küçülür; bant genişliği ve TTFB iyileşir.",
        example=r'''app.Use(compress.New(compress.Config{
    Level: compress.LevelBestSpeed,
})))''',
        config=[("Next", "Atla", "`nil`"), ("Level", "Sıkıştırma seviyesi", "LevelDefault")],
        dene="Büyük JSON dön; `Accept-Encoding: gzip` ile boyut farkını ölç.",
        hatalar=[("Zaten sıkışık dosyada compress", "Static için MaxAge + compress dikkat")],
        quiz=[("Hangi header?", "Content-Encoding")],
        odev="1MB JSON'da sıkıştırma oranını hesapla.",
    ),
    "etag": dict(
        nedir="**ETag**, yanıt içeriğine hash tag ekler; istemci `If-None-Match` ile **304 Not Modified** alabilir.",
        neden="Değişmeyen kaynaklarda bant genişliği tasarrufu.",
        example=r'''app.Use(etag.New())''',
        config=[("Next", "Atla", "`nil`"), ("Weak", "Zayıf ETag", "false")],
        dene="Aynı kaynağa iki istek; ikincide 304 bekle.",
        hatalar=[("Dinamik kişisel veride ETag", "Cache politikasına dikkat")],
        quiz=[("304 ne zaman?", "İçerik değişmediyse")],
        odev="Static + ETag kombinasyonunu dene.",
    ),
    "favicon": dict(
        nedir="**Favicon**, `/favicon.ico` isteğine icon dosyası veya bellekten yanıt verir.",
        neden="Tarayıcı otomatik favicon ister; 404 log kirliliği oluşur.",
        example=r'''app.Use(favicon.New(favicon.Config{
    File: "./public/favicon.ico",
})))''',
        config=[("Next", "Atla", "`nil`"), ("File", "Icon dosya yolu", ""), ("CacheDuration", "Cache-Control max-age", "0")],
        dene="Tarayıcıda `/favicon.ico` 200 döndüğünü gör.",
        hatalar=[("Dosya yolu yanlış", "embed veya absolute path")],
        quiz=[("Hangi path?", "/favicon.ico")],
        odev="embed.FS ile favicon sun.",
    ),
    "envvar": dict(
        nedir="**EnvVar**, ortam değişkenlerini istek context'ine veya `c.Locals`'a enjekte eder.",
        neden="Handler'da `os.Getenv` tekrarını azaltır; testte mock env kolaylaşır.",
        example=r'''app.Use(envvar.New(envvar.Config{
    Vars: map[string]string{
        "APP_ENV": "APP_ENV",
    },
})))''',
        config=[("Next", "Atla", "`nil`"), ("Vars", "Locals key → env adı map", "{}")],
        dene="APP_ENV set et; handler'da locals'tan oku.",
        hatalar=[("Secret'ı locals'a koymak", "Hassas değerleri loglama")],
        quiz=[("Ne enjekte eder?", "Ortam değişkeni değerleri")],
        odev="Config struct'ı env'den doldur.",
    ),
    "redirect": dict(
        nedir="**Redirect middleware**, HTTPS zorlama, www/non-www, trailing slash yönlendirmesi yapar.",
        neden="SEO, güvenlik (HTTP→HTTPS) ve tutarlı URL yapısı.",
        example=r'''app.Use(redirect.New(redirect.Config{
    Rules: map[string]string{
        "/old": "/new",
    },
    StatusCode: fiber.StatusMovedPermanently,
})))''',
        config=[
            ("Rules", "Kaynak → hedef map", "{}"),
            ("StatusCode", "Yönlendirme kodu", "302"),
            ("TrailingSlash", "Slash ekle/kaldır", "false"),
        ],
        dene="`/old` isteği `/new`'e 301/302 ile gitsin.",
        hatalar=[("API POST'ta redirect", "Method değişimine dikkat")],
        quiz=[("301 vs 302?", "Kalıcı vs geçici")],
        odev="HTTP'den HTTPS'e yönlendirme kuralı yaz.",
    ),
    "pprof": dict(
        nedir="**Pprof**, Go runtime profil endpoint'lerini (`/debug/pprof/`) sunar.",
        neden="CPU, heap, goroutine analizi için standart Go aracı.",
        example=r'''app.Use(pprof.New(pprof.Config{
    Prefix: "/debug/pprof",
})))''',
        config=[("Prefix", "URL prefix", "/debug/pprof")],
        dene="`/debug/pprof/` tarayıcıda aç; `go tool pprof` ile profil al.",
        hatalar=[("Prod'da auth'suz pprof", "BasicAuth veya IP kısıtı ekle")],
        quiz=[("Ne profillenir?", "CPU, heap, goroutine")],
        odev="30 saniyelik CPU profili al ve top fonksiyonları listele.",
    ),
}

for i, (fname, num, title, key, pkg) in enumerate(MW_32):
    c = MW_CONTENT[key]
    prereq = "Ders 3.1.7" if i == 0 else f"Ders 3.2.{i}"
    nxt_i = i + 2
    nxt_file = MW_32[i + 1][0] if i + 1 < len(MW_32) else "03-01-basicauth.md"
    nxt_num = f"3.2.{nxt_i}" if i + 1 < len(MW_32) else "3.3.1"
    if key == "logger":
        ex = c["example"]
    else:
        use_lines = c["example"].strip()
        extra_import = ""
        if key == "requestid":
            extra_import = '\n    "github.com/gofiber/fiber/v3/middleware/logger"'
        ex = f'''package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "{pkg}"{extra_import}
)

func main() {{
    app := fiber.New()
    {use_lines}
    app.Get("/", func(c fiber.Ctx) error {{
        return c.SendString("ok")
    }})
    log.Fatal(app.Listen(":3000"))
}}'''
    nasil = mw_block(pkg, key, ex, c["config"], c.get("extra", ""))
    LESSONS.append(dict(
        filename=fname, num=num, title=title, level="🟢", modul="Modül 3.2",
        sure="~25 dk", prereq=prereq, nedir=c["nedir"], neden=c["neden"],
        nasil=nasil, dene=c["dene"],
        hatalar=[(h, s) for h, s in c["hatalar"]],
        quiz=[(q, a) for q, a in c["quiz"]],
        odev=f"{title} middleware'ini projene ekle; config tablosundan 2 alanı değiştirip davranış farkını yaz.",
        next_file=nxt_file, next_title=nxt_num,
    ))

# ── Modül 3.3 — security ──
MW_33 = [
    ("03-01-basicauth.md", "3.3.1", "BasicAuth", "basicauth", "RFC 7617 HTTP Basic; hash'li parola"),
    ("03-02-keyauth.md", "3.3.2", "KeyAuth", "keyauth", "API key; KeyLookup ve extractor"),
    ("03-03-csrf.md", "3.3.3", "CSRF", "csrf", "Cross-site request forgery token"),
    ("03-04-encryptcookie.md", "3.3.4", "EncryptCookie", "encryptcookie", "Cookie AES şifreleme"),
    ("03-05-session.md", "3.3.5", "Session", "session", "Sunucu tarafı oturum; storage driver"),
    ("03-06-idempotency.md", "3.3.6", "Idempotency", "idempotency", "Tekrarlanan POST/PUT koruması"),
    ("03-07-earlydata.md", "3.3.7", "EarlyData", "earlydata", "TLS 1.3 0-RTT early data kontrolü"),
    ("03-08-jwt.md", "3.3.8", "JWT", "jwt", "github.com/gofiber/contrib/v3/jwt"),
    ("03-09-paseto.md", "3.3.9", "Paseto", "paseto", "github.com/gofiber/contrib/v3/paseto"),
    ("03-10-casbin.md", "3.3.10", "Casbin", "casbin", "github.com/gofiber/contrib/v3/casbin"),
]

SEC_EXAMPLES = {
    "basicauth": ('basicauth.New(basicauth.Config{\n    Users: map[string]string{"admin": "secret"},\n    Realm: "Korumalı Alan",\n})', [("Users", "Kullanıcı→parola map (bcrypt destekli)", "{}"), ("Realm", "401 realm metni", "Fiber"), ("Authorizer", "Özel doğrulama", "`nil`"), ("Unauthorized", "401 handler", "default")]),
    "keyauth": ('keyauth.New(keyauth.Config{\n    KeyLookup: "header:Authorization",\n    Validator: func(c fiber.Ctx, key string) (bool, error) {\n        return key == "sk_live_xxx", nil\n    },\n})', [("KeyLookup", "key konumu (header/query/cookie)", "header:Authorization"), ("Validator", "Doğrulama fonksiyonu", "zorunlu"), ("ErrorHandler", "Hata yanıtı", "default"), ("SuccessHandler", "Başarı sonrası", "`nil`")]),
    "csrf": ('csrf.New(csrf.Config{\n    KeyLookup: "header:X-Csrf-Token",\n    CookieName: "csrf_",\n})', [("KeyLookup", "Token lookup", "header:X-Csrf-Token"), ("CookieName", "Cookie adı", "csrf_"), ("SingleUseToken", "Tek kullanımlık token", "false"), ("TrustedOrigins", "Güvenilir origin", "[]")]),
    "encryptcookie": ('encryptcookie.New(encryptcookie.Config{\n    Key: "32-byte-key........................",\n})', [("Key", "32 byte AES key", "zorunlu"), ("CookieName", "Şifrelenecek cookie", "tümü"), ("Except", "Muaf cookie'ler", "[]")]),
    "session": ('session.New(session.Config{\n    CookieHTTPOnly: true,\n    Expiration: 24 * time.Hour,\n})', [("Expiration", "Oturum süresi", "24h"), ("Storage", "fiber.Storage implementasyonu", "memory"), ("CookieSecure", "Secure flag", "false"), ("KeyGenerator", "Session ID üretici", "uuid")]),
    "idempotency": ('idempotency.New(idempotency.Config{\n    Header: "Idempotency-Key",\n    Storage: memory.New(),\n})', [("Header", "Idempotency header", "Idempotency-Key"), ("Storage", "Yanıt cache store", "memory"), ("TTL", "Anahtar ömrü", "24h")]),
    "earlydata": ('earlydata.New(earlydata.Config{\n    Reject: true,\n})', [("Reject", "0-RTT isteği reddet", "false"), ("Next", "Atla", "`nil`")]),
    "jwt": ('jwt.New(jwt.Config{\n    SigningKey: jwt.SigningKey{Key: []byte("secret")},\n    TokenLookup: "header:Authorization",\n    AuthScheme: "Bearer",\n})', [("SigningKey", "HMAC/RSA anahtar", "zorunlu"), ("TokenLookup", "Token konumu", "header:Authorization"), ("SuccessHandler", "Doğrulama sonrası", "`nil`"), ("ErrorHandler", "401 handler", "default")]),
    "paseto": ('paseto.New(paseto.Config{\n    SymmetricKey: []byte("32-byte-key-for-paseto-v2-local!!"),\n    TokenLookup: "header:Authorization",\n})', [("SymmetricKey", "v2.local anahtar", "zorunlu"), ("TokenLookup", "Token konumu", "header:Authorization")]),
    "casbin": ('casbin.New(casbin.Config{\n    ModelFile: "./model.conf",\n    PolicyFile: "./policy.csv",\n    Lookup: func(c fiber.Ctx) (string, error) {\n        return c.Locals("role").(string), nil\n    },\n})', [("ModelFile", "Casbin model", "zorunlu"), ("PolicyFile", "Politika CSV", "zorunlu"), ("Lookup", "Subject bulucu", "zorunlu"), ("Unauthorized", "403 handler", "default")]),
}

for i, (fname, num, title, key, desc) in enumerate(MW_33):
    ex_body, cfg = SEC_EXAMPLES[key]
    if key == "jwt":
        pkg = "github.com/gofiber/contrib/v3/jwt"
        use_line = ex_body
    elif key in ("paseto", "casbin"):
        pkg = f"github.com/gofiber/contrib/v3/{key}"
        use_line = ex_body
    else:
        pkg = f"github.com/gofiber/fiber/v3/middleware/{key}"
        use_line = ex_body
    example = f'''package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "{pkg}"
)

func main() {{
    app := fiber.New()
    app.Use({use_line})
    app.Get("/protected", func(c fiber.Ctx) error {{
        return c.JSON(fiber.Map{{"ok": true}})
    }})
    log.Fatal(app.Listen(":3000"))
}}'''
    prereq = "Ders 3.2.12" if i == 0 else f"Ders 3.3.{i}"
    nxt = (MW_33[i + 1][0], f"3.3.{i + 2}") if i + 1 < len(MW_33) else ("04-01-cache.md", "3.4.1")
    LESSONS.append(dict(
        filename=fname, num=num, title=title, level="🟡", modul="Modül 3.3",
        sure="~30 dk", prereq=prereq,
        nedir=f"**{title}** middleware: {desc}.",
        neden=f"Gerçek API'lerde {title.lower()} katmanı olmadan endpoint'ler saldırıya veya yetkisiz erişime açıktır.",
        nasil=mw_block(pkg, key, example, cfg),
        dene=f"1. Korumalı route'a yetkisiz istek → 401/403.\n2. Geçerli kimlik bilgisi ile 200.\n3. Logger'da `${{{'username' if key=='basicauth' else 'api-key' if key=='keyauth' else 'session-id' if key=='session' else 'status'}}}` tag'ini gözlemle (varsa).",
        hatalar=[
            ("Secret'ı koda gömmek", "Ortam değişkeni kullan"),
            ("HTTPS olmadan cookie auth", "TLS zorunlu"),
            ("Auth'u logger'dan önce", "Observability için logger önce"),
        ],
        quiz=[
            (f"{title} ne korur?", desc.split(";")[0]),
            ("Token/key nereden okunur?", "KeyLookup / TokenLookup config"),
            ("401 vs 403?", "Kimlik yok vs yetki yok"),
        ],
        odev=f"{title} ile `/api/admin` route'unu koru; Postman koleksiyonu oluştur.",
        next_file=nxt[0], next_title=nxt[1],
    ))

# ── Modül 3.4 — infra ──
MW_34 = [
    ("04-01-cache.md", "3.4.1", "Cache", "cache"),
    ("04-02-limiter.md", "3.4.2", "Limiter", "limiter"),
    ("04-03-timeout.md", "3.4.3", "Timeout", "timeout"),
    ("04-04-proxy.md", "3.4.4", "Proxy", "proxy"),
    ("04-05-healthcheck.md", "3.4.5", "Healthcheck", "healthcheck"),
    ("04-06-monitor.md", "3.4.6", "Monitor", "monitor"),
    ("04-07-static-filesystem.md", "3.4.7", "Static / Filesystem", "static"),
    ("04-08-sse.md", "3.4.8", "SSE", "sse"),
    ("04-09-adaptor.md", "3.4.9", "Adaptor", "adaptor"),
    ("04-10-circuit-breaker.md", "3.4.10", "Circuit Breaker", "circuitbreaker"),
]

INFRA = {
    "cache": ("Yanıt gövdesini storage'da önbellekler", "cache.New(cache.Config{Expiration: 1 * time.Minute, Storage: memory.New()})", [("Expiration", "TTL", "1m"), ("Storage", "fiber.Storage", "memory"), ("Next", "Atla", "`nil`"), ("CacheHeader", "X-Cache header", "true")]),
    "limiter": ("IP veya key bazlı rate limit", "limiter.New(limiter.Config{Max: 100, Expiration: 1 * time.Minute})", [("Max", "Pencere başına istek", "5"), ("Expiration", "Pencere süresi", "1m"), ("KeyGenerator", "Limit anahtarı", "IP"), ("Storage", "Sayac store", "memory")]),
    "timeout": ("Handler süresini sınırlar; context cancel", "timeout.New(timeout.Config{Timeout: 5 * time.Second})", [("Timeout", "Maksimum süre", "1s"), ("OnTimeout", "Timeout handler", "default")]),
    "proxy": ("Reverse proxy; upstream'e yönlendirir", "proxy.Balancer(proxy.Config{Servers: []string{\"http://127.0.0.1:8081\"}})", [("Servers", "Upstream URL'ler", "[]"), ("ModifyRequest", "İstek düzenleme", "`nil`"), ("TrustProxy", "X-Forwarded güven", "false")]),
    "healthcheck": ("Liveness/readiness/startup probe", "healthcheck.New(healthcheck.Config{ReadinessProbe: func(c fiber.Ctx) bool { return true }})", [("LivenessProbe", "Canlı mı", "`nil`"), ("ReadinessProbe", "Trafik alabilir mi", "`nil`"), ("StartupProbe", "Başlangıç tamam mı", "`nil`")]),
    "monitor": ("Canlı metrik dashboard (CPU, RAM, req/s)", "monitor.New(monitor.Config{Title: \"My API\"})", [("Title", "Dashboard başlığı", "Fiber Monitor"), ("Refresh", "Yenileme ms", "1000")]),
    "static": ("Statik dosya sunumu; embed.FS destekli", "app.Use(\"/public\", static.New(\"./public\", static.Config{MaxAge: 3600}))", [("MaxAge", "Cache-Control max-age", "0"), ("Browse", "Dizin listeleme", "false"), ("Download", "Content-Disposition", "false")]),
    "sse": ("Server-Sent Events akışı", "sse.New(); sse.Register(app, \"events\", handler)", [("MaxConnections", "Bağlantı limiti", "0"), ("Retry", "Retry ms", "3000")]),
    "adaptor": ("net/http handler ↔ Fiber dönüşümü", "adaptor.HTTPHandler(http.HandlerFunc(...))", [("HTTPHandler", "std lib handler sarmalama", "—"), ("HTTPHandlerFunc", "Func sarmalama", "—")]),
    "circuitbreaker": ("Upstream hata oranı yüksekse devreyi açar", "circuitbreaker.New(circuitbreaker.Config{Timeout: 30 * time.Second})", [("Timeout", "Açık devre süresi", "30s"), ("MaxFailures", "Hata eşiği", "5"), ("Response", "Açık devre yanıtı", "503")]),
}

for i, (fname, num, title, key) in enumerate(MW_34):
    desc, ex_cfg, cfg = INFRA[key]
    pkg = f"github.com/gofiber/fiber/v3/middleware/{key}" if key != "circuitbreaker" else "github.com/gofiber/contrib/v3/circuitbreaker"
    example = f'''package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
    "{pkg}"
)

func main() {{
    app := fiber.New()
    // {title}
    app.Use({ex_cfg})
    app.Get("/", func(c fiber.Ctx) error {{
        return c.SendString("ok")
    }})
    log.Fatal(app.Listen(":3000"))
}}'''
    prereq = "Ders 3.3.10" if i == 0 else f"Ders 3.4.{i}"
    nxt = (MW_34[i + 1][0], f"3.4.{i + 2}") if i + 1 < len(MW_34) else ("05-01-opentelemetry-tracing.md", "3.5.1")
    LESSONS.append(dict(
        filename=fname, num=num, title=title, level="🟡", modul="Modül 3.4",
        sure="~30 dk", prereq=prereq,
        nedir=f"**{title}**: {desc}.",
        neden="Ölçek, güvenilirlik ve operasyonel görünürlük için altyapı middleware'leri prod stack'in parçasıdır.",
        nasil=mw_block(pkg, key if key != "circuitbreaker" else "circuitbreaker", example, cfg),
        dene=f"1. Middleware'i ekle ve davranışı test et.\n2. Config'den bir alanı değiştir.\n3. Yük altında (hey/wrk) etkisini gözlemle.",
        hatalar=[("Prod'da memory storage", "Redis gibi paylaşımlı store"), ("Timeout çok kısa", "p99 latency'ye göre ayarla"), ("Healthcheck'i auth'a kapatma", "K8s probe muaf tut")],
        quiz=[(f"{title} ne yapar?", desc), ("Storage neden önemli?", "Prefork'ta paylaşımlı state"), ("Healthcheck türleri?", "Liveness, readiness, startup")],
        odev=f"{title} ile mini demo; README'ye config tablosu ekle.",
        next_file=nxt[0], next_title=nxt[1],
    ))

# ── Modül 3.5 — contrib ──
MW_35 = [
    ("05-01-opentelemetry-tracing.md", "3.5.1", "OpenTelemetry tracing (otelfiber)", "otelfiber", "github.com/gofiber/contrib/v3/otelfiber"),
    ("05-02-zap-zerolog-entegrasyonu.md", "3.5.2", "Zap/Zerolog entegrasyonu", "fiberzap", "github.com/gofiber/contrib/fiberzap/v2"),
    ("05-03-openapi-swagger-dokumantasyonu.md", "3.5.3", "OpenAPI/Swagger dokümantasyonu", "swagger", "github.com/gofiber/contrib/v3/swagger"),
    ("05-04-websocket-gercek-zamanli-iletisim.md", "3.5.4", "WebSocket gerçek zamanlı iletişim", "websocket", "github.com/gofiber/contrib/v3/websocket"),
    ("05-05-socket-io-protokolu.md", "3.5.5", "Socket.io protokolü", "socketio", "github.com/gofiber/contrib/v3/socketio"),
    ("05-06-coklu-dil-destegi.md", "3.5.6", "Çoklu dil desteği (i18n)", "fiberi18n", "github.com/gofiber/contrib/v3/fiberi18n"),
    ("05-07-hata-izleme.md", "3.5.7", "Hata izleme (Sentry)", "sentry", "github.com/gofiber/contrib/v3/sentry"),
    ("05-08-fine-grained-profiling.md", "3.5.8", "Fine-grained profiling (fgprof)", "fgprof", "github.com/gofiber/contrib/v3/fgprof"),
    ("05-09-brotli-sikistirma.md", "3.5.9", "Brotli sıkıştırma", "brotli", "github.com/gofiber/contrib/v3/brotli"),
]

CONTRIB = {
    "otelfiber": ("Dağıtık trace span'leri üretir", "app.Use(otelfiber.Middleware())", [("Next", "Atla", "`nil`"), ("TracerProvider", "OTel provider", "global")]),
    "fiberzap": ("Zap logger'ı Fiber AllLogger'a bağlar", "zap := fiberzap.NewLogger(); log.SetLogger(zap)", [("ExtraKeys", "Context key'ler", "[]"), ("LoggerConfig", "Zap config", "default")]),
    "swagger": ("Swagger UI + OpenAPI spec sunar", "app.Use(swagger.New(swagger.Config{FilePath: \"./docs/swagger.json\"}))", [("FilePath", "OpenAPI JSON/YAML", "—"), ("Path", "UI path", "/swagger")]),
    "websocket": ("WebSocket upgrade ve mesajlaşma", "app.Get(\"/ws\", websocket.New(handler))", [("RecoverHandler", "Panic handler", "default"), ("Origins", "İzinli origin", "[]")]),
    "socketio": ("Socket.io protokol uyumluluğu", "io := socketio.New(); app.Route(\"/socket.io\", io)", [("PingInterval", "Ping süresi", "25s"), ("PingTimeout", "Timeout", "60s")]),
    "fiberi18n": ("Accept-Language ile çeviri", "app.Use(fiberi18n.New(fiberi18n.Config{RootPath: \"./locales\"}))", [("RootPath", "JSON locale dosyaları", "—"), ("DefaultLanguage", "Varsayılan dil", "en")]),
    "sentry": ("Panic ve hataları Sentry'ye gönderir", "app.Use(sentry.New(sentry.Config{DSN: os.Getenv(\"SENTRY_DSN\")}))", [("DSN", "Sentry DSN", "—"), ("Repanic", "Yeniden panic", "false")]),
    "fgprof": ("Düşük overhead CPU profiling", "app.Use(fgprof.New())", [("Prefix", "Endpoint prefix", "/debug/fgprof")]),
    "brotli": ("Brotli sıkıştırma (compress alternatifi)", "app.Use(brotli.New(brotli.Config{Level: brotli.DefaultCompression}))", [("Level", "Sıkıştırma seviyesi", "DefaultCompression")]),
}

for i, (fname, num, title, key, pkg) in enumerate(MW_35):
    desc, ex_cfg, cfg = CONTRIB[key]
    example = f'''package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
    "{pkg}"
)

func main() {{
    app := fiber.New()
    {ex_cfg}
    app.Get("/", func(c fiber.Ctx) error {{
        return c.SendString("ok")
    }})
    log.Fatal(app.Listen(":3000"))
}}'''
    prereq = "Ders 3.4.10" if i == 0 else f"Ders 3.5.{i}"
    nxt = (MW_35[i + 1][0], f"3.5.{i + 2}") if i + 1 < len(MW_35) else (None, None)
    LESSONS.append(dict(
        filename=fname, num=num, title=title, level="🔴", modul="Modül 3.5",
        sure="~35 dk", prereq=prereq,
        nedir=f"**{title.split('(')[0].strip()}**: {desc}. Contrib paketi — Fiber core dışı ekosistem.",
        neden="Observability, gerçek zamanlı iletişim ve gelişmiş sıkıştırma prod ihtiyaçlarıdır; contrib resmi topluluk paketleridir.",
        nasil=mw_block(pkg, key, example, cfg),
        dene=f"1. `go get {pkg}`\n2. Minimal örneği çalıştır.\n3. Resmi docs'tan bir config alanını değiştir.",
        hatalar=[("Contrib sürüm uyumsuzluğu", "Fiber v3 ile eşleşen contrib tag"), ("Prod secret hardcode", "Env kullan"), ("WebSocket'te origin *", "Origins kısıtla")],
        quiz=[("Contrib vs core?", "Core fiber repo; contrib ayrı modül"), ("otelfiber ne?", "OpenTelemetry trace middleware"), ("brotli vs compress?", "Brotli daha iyi oran, daha yavaş")],
        odev=f"{title} PoC yaz; `notlarim/{num.replace('.', '-')}.md` özetle.",
        next_file=nxt[0], next_title=nxt[1],
    ))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    for lesson in LESSONS:
        fname, body = L(**lesson)
        path = OUT / fname
        path.write_text(body, encoding="utf-8")
        count += 1
        print(f"  wrote {path.relative_to(ROOT)}")
    print(f"\nToplam yazılan ders: {count}")


if __name__ == "__main__":
    main()
