# Ek B — Fiber v3 API Migration Referansı (v2 → v3 Tam Tablo)

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 2 + Ders 8.23

---

## 1. Bu Nedir?

Fiber **v2**'den **v3**'e geçişte değişen API'lerin tam referans tablosu. TaskFlow capstone ve mevcut v2 projelerinde hızlı bakış için.

---

## 2. Neden Lazım?

- Tek tek dokümantasyon aramak yerine tek sayfa
- Code review'da breaking change kontrolü
- Otomatik find-replace sonrası manuel düzeltme listesi

---

## 3. Tam Migration Tablosu

### Import ve temel tipler

| v2 | v3 | Not |
|----|-----|-----|
| `github.com/gofiber/fiber/v2` | `github.com/gofiber/fiber/v3` | Import değişir |
| `fiber.New()` | `fiber.New()` | Aynı |
| `func(c *fiber.Ctx) error` | `func(c fiber.Ctx) error` | **Pointer → interface** |
| `fiber.Handler` | `fiber.Handler` | İmza `fiber.Ctx` kullanır |
| `fiber.Error` | `fiber.Error` | Aynı |

### Request body ve binding

| v2 | v3 | Not |
|----|-----|-----|
| `c.BodyParser(&v)` | `c.Bind().Body(&v)` | **Yeni Bind API** |
| `c.QueryParser(&v)` | `c.Bind().Query(&v)` | Query string bind |
| `c.Params("id")` | `c.Params("id")` | Aynı |
| `c.Query("q")` | `c.Query("q")` | Aynı |
| `c.QueryInt("limit", 10)` | `c.QueryInt("limit", 10)` | Kontrol et — API mevcut |
| `c.Get("Header")` | `c.Get("Header")` | Aynı |
| `c.FormValue("key")` | `c.FormValue("key")` | Aynı |
| `c.FormFile("file")` | `c.FormFile("file")` | Multipart |

### Response

| v2 | v3 | Not |
|----|-----|-----|
| `c.JSON(v)` | `c.JSON(v)` | Aynı |
| `c.Status(201).JSON(v)` | `c.Status(201).JSON(v)` | Aynı |
| `c.SendString("ok")` | `c.SendString("ok")` | Aynı |
| `c.SendStatus(204)` | `c.SendStatus(204)` | Aynı |
| `c.Redirect("/path", 302)` | `c.Redirect().To("/path")` | **API değişti** |
| `c.Set("Header", "val")` | `c.Set("Header", "val")` | Aynı |

### Context ve lifecycle

| v2 | v3 | Not |
|----|-----|-----|
| `c.Context()` | `c.Context()` | `context.Context` döner |
| `c.Locals("key", val)` | `c.Locals("key", val)` | Aynı |
| `c.Locals("key")` | `c.Locals("key")` | Aynı |
| `c.Next()` | `c.Next()` | Middleware zinciri |
| `c.Route().Path` | `c.Route().Path` | Route bilgisi |

### App ve routing

| v2 | v3 | Not |
|----|-----|-----|
| `app.Get("/path", h)` | `app.Get("/path", h)` | Aynı |
| `app.Use(mw)` | `app.Use(mw)` | Aynı |
| `app.Group("/api")` | `app.Group("/api")` | Aynı |
| `app.Listen(":3000")` | `app.Listen(":3000")` | Aynı |
| `app.Shutdown()` | `app.Shutdown()` | Graceful shutdown |
| `app.Hooks()` | `app.Hooks()` | Lifecycle hooks |

### Config

| v2 | v3 | Not |
|----|-----|-----|
| `fiber.Config{ErrorHandler}` | `fiber.Config{ErrorHandler}` | İmza `fiber.Ctx` |
| `fiber.Config{Immutable}` | `fiber.Config{Immutable}` | Performans/güvenlik |
| `fiber.Config{BodyLimit}` | `fiber.Config{BodyLimit}` | Max body |
| `fiber.Config{Prefork}` | `fiber.Config{Prefork}` | Multi-process |

### Error handler

| v2 | v3 | Not |
|----|-----|-----|
| `func(c *fiber.Ctx, err error) error` | `func(c fiber.Ctx, err error) error` | İmza değişir |
| `fiber.NewError(400, "msg")` | `fiber.NewError(400, "msg")` | Aynı |
| `fiber.ErrUnauthorized` | `fiber.ErrUnauthorized` | Sabitler |

### Middleware (resmi)

| v2 import | v3 import | Not |
|-----------|-----------|-----|
| `middleware/cors` | `middleware/cors` | v3 branch |
| `middleware/limiter` | `middleware/limiter` | v3 branch |
| `middleware/logger` | `middleware/logger` | v3 branch |
| `middleware/recover` | `middleware/recover` | v3 branch |
| `middleware/helmet` | `middleware/helmet` | Security headers |
| `middleware/compress` | `middleware/compress` | Gzip |
| `middleware/requestid` | `middleware/requestid` | Trace ID |
| `middleware/pprof` | `middleware/pprof` | Profiling |

### Test

| v2 | v3 | Not |
|----|-----|-----|
| `app.Test(req)` | `app.Test(req)` | `*http.Request` |
| `httptest.NewRequest` | `httptest.NewRequest` | stdlib |

### SSE / Stream

| v2 | v3 | Not |
|----|-----|-----|
| `c.Context().SetBodyStreamWriter` | `c.Write()` + `c.Flush()` | **SSE yaklaşımı** |
| `c.Set("Content-Type", "text/event-stream")` | Aynı | SSE header |

### Cookies

| v2 | v3 | Not |
|----|-----|-----|
| `c.Cookies("name")` | `c.Cookies("name")` | Okuma |
| `c.Cookie(&fiber.Cookie{...})` | `c.Cookie(&fiber.Cookie{...})` | Yazma |

### Static files

| v2 | v3 | Not |
|----|-----|-----|
| `app.Static("/", "./public")` | `app.Static("/", "./public")` | Aynı |

### Adaptor (net/http)

| v2 | v3 | Not |
|----|-----|-----|
| `adaptor.HTTPHandler(h)` | `adaptor.HTTPHandler(h)` | stdlib handler mount |

---

## 4. Toplu Geçiş Komutları

```powershell
# 1. Import
(Get-ChildItem -Recurse -Filter *.go) | ForEach-Object {
    (Get-Content $_.FullName) -replace 'fiber/v2', 'fiber/v3' | Set-Content $_.FullName
}

# 2. Handler imzası — manuel veya regex dikkatli
# *fiber.Ctx → fiber.Ctx

# 3. BodyParser
# c.BodyParser( → c.Bind().Body(

go mod tidy
go build ./...
go test ./...
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Sadece import değiştirmek | Handler + Bind + ErrorHandler |
| v2 middleware v3'te | Paket v3 uyumlu sürüm |
| `Redirect` eski imza | `c.Redirect().To()` |
| SSE stream API farkı | Write/Flush pattern |

---

## 6. Mini Quiz

**S1:** En kritik 3 breaking change?

**S2:** `BodyParser` yerine?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Import v3, `*fiber.Ctx` → `fiber.Ctx`, `BodyParser` → `Bind().Body`.

**C2:** `c.Bind().Body(&struct)`.

</details>

---

## 7. Ödev

Kendi v2 projen varsa bu tabloyu satır satır işaretle; kalan maddeleri issue olarak kaydet.

---

## Sonraki Ek

→ [Ek C — Middleware karar ağacı](ek-c-middleware-karar-agaci-hangi-middleware-ne-zaman.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
