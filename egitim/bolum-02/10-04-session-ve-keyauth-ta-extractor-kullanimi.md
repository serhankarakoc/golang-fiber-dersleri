# Ders 2.10.4 — Session ve KeyAuth'ta extractor kullanımı

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.10.3

---

## 1. Bu Nedir?

**Session** ve **KeyAuth** middleware'leri, v3'te oturum ID'si ve API anahtarı okumak için `extractors` paketini doğrudan kullanır. v2'deki `KeyLookup: "cookie:session_id"` string formatı kaldırıldı; yerine tip güvenli `Extractor` alanı geldi.

| Middleware | Varsayılan extractor | Tipik override |
|------------|---------------------|----------------|
| Session | `FromCookie("session_id")` | `FromHeader("X-Session-ID")` (API) |
| KeyAuth | `FromAuthHeader("Bearer")` | `FromHeader("X-API-Key")`, `FromCookie` |

---

## 2. Neden Lazım?

Web ve API istemcileri aynı backend'e farklı kanallardan bağlanır:

- **Web:** Cookie tabanlı oturum
- **Mobil/API:** Bearer token veya custom header
- **KeyAuth:** Servisler arası API key

Extractor sayesinde tek middleware config'i `Chain` ile çoklu kaynağı destekler; v2'de string birleştirme (`"cookie:sid,header:X-Sid"`) gerekmez.

---

## 3. Nasıl Yapılır?

### KeyAuth — cookie

```go
package main

import (
    "crypto/sha256"
    "crypto/subtle"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/extractors"
    "github.com/gofiber/fiber/v3/middleware/keyauth"
)

var apiKey = "correct horse battery staple"

func validateAPIKey(c fiber.Ctx, key string) (bool, error) {
    hashedAPIKey := sha256.Sum256([]byte(apiKey))
    hashedKey := sha256.Sum256([]byte(key))
    if subtle.ConstantTimeCompare(hashedAPIKey[:], hashedKey[:]) == 1 {
        return true, nil
    }
    return false, keyauth.ErrMissingOrMalformedAPIKey
}

func main() {
    app := fiber.New()

    app.Use(keyauth.New(keyauth.Config{
        Extractor: extractors.FromCookie("access_token"),
        Validator: validateAPIKey,
    }))

    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Kimlik dogrulandi!")
    })

    app.Listen(":3000")
}
```

### KeyAuth — Bearer (varsayılan)

```go
app.Use(keyauth.New(keyauth.Config{
    Validator: validateAPIKey,
    // Extractor varsayilan: extractors.FromAuthHeader("Bearer")
}))

// curl -H "Authorization: Bearer correct horse battery staple" ...
```

### KeyAuth — Chain (header + query fallback)

```go
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.Chain(
        extractors.FromHeader("X-API-Key"),
        extractors.FromQuery("api_key"),
    ),
    Validator: validateAPIKey,
}))
```

### Session — web (cookie)

```go
import (
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/extractors"
    "github.com/gofiber/fiber/v3/middleware/session"
    "github.com/gofiber/storage/redis/v3"
)

app.Use(session.New(session.Config{
    Storage:         redis.New(redis.Config{Host: "127.0.0.1", Port: 6379}),
    IdleTimeout:     30 * time.Minute,
    AbsoluteTimeout: 24 * time.Hour,
    CookieSecure:    true,
    CookieHTTPOnly:  true,
    CookieSameSite:  "Lax",
    Extractor:       extractors.FromCookie("__Host-session_id"),
}))

app.Get("/", func(c fiber.Ctx) error {
    sess := session.FromContext(c)
    count, _ := sess.Get("visits").(int)
    count++
    sess.Set("visits", count)
    return c.JSON(fiber.Map{"ziyaret": count})
})
```

### Session — API (header)

```go
app.Use(session.New(session.Config{
    Storage:     redis.New(),
    Extractor:   extractors.FromHeader("X-Session-Token"),
    IdleTimeout: time.Hour,
}))

app.Post("/api/data", func(c fiber.Ctx) error {
    sess := session.FromContext(c)
    calls, _ := sess.Get("api_calls").(int)
    calls++
    sess.Set("api_calls", calls)
    return c.JSON(fiber.Map{"calls": calls})
})
```

### Session — çoklu kaynak (web + API)

```go
app.Use(session.New(session.Config{
    Extractor: extractors.Chain(
        extractors.FromCookie("session_id"),   // web
        extractors.FromHeader("X-Session-ID"), // API
        extractors.FromQuery("session_id"),    // fallback (dikkatli)
    ),
}))
```

### v2 → v3 KeyLookup migrasyon tablosu

| v2 KeyLookup | v3 Extractor |
|--------------|--------------|
| `"cookie:session_id"` | `extractors.FromCookie("session_id")` |
| `"header:X-Session-ID"` | `extractors.FromHeader("X-Session-ID")` |
| `"query:session_id"` | `extractors.FromQuery("session_id")` |
| `"form:session_id"` | `extractors.FromForm("session_id")` |
| `"cookie:sid,header:X-Sid"` | `extractors.Chain(FromCookie("sid"), FromHeader("X-Sid"))` |

### KeyAuth token context'ten okuma

```go
import "github.com/gofiber/fiber/v3/middleware/keyauth"

app.Get("/profil", func(c fiber.Ctx) error {
    token := keyauth.TokenFromContext(c)
    return c.JSON(fiber.Map{"token_var": token != ""})
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. KeyAuth cookie örneğini curl `--cookie` ile test et.
2. Bearer header ile varsayılan KeyAuth'u dene.
3. Session cookie ile ziyaret sayacını artır; cookie'yi silince yeni oturum başladığını gör.
4. Session header extractor ile `X-Session-Token` göndererek API akışını test et.
5. Aynı cookie adını KeyAuth ve Session'da paylaşma — çakışma yarat.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Session'da `AbsoluteTimeout < IdleTimeout` | Absolute ≥ Idle |
| KeyAuth Validator nil | Validator zorunlu; panic olur |
| Aynı cookie adı iki middleware'de | Farklı adlar: `access_token` vs `session_id` |
| Session Bearer extractor (yazma) | Session Bearer'dan okur ama response'a yazmaz |
| v2 KeyLookup string taşımak | extractors fonksiyonlarına geç |

---

## 6. Mini Quiz

**S1:** KeyAuth varsayılan extractor?

**S2:** Session varsayılan extractor?

**S3:** v2 `"cookie:sid,header:X-Sid"` v3'te nasıl yazılır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `extractors.FromAuthHeader("Bearer")`
**C2:** `extractors.FromCookie("session_id")`
**C3:** `extractors.Chain(extractors.FromCookie("sid"), extractors.FromHeader("X-Sid"))`

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Hem web (cookie session) hem API (Bearer KeyAuth) destekleyen tek uygulama yaz:

- `/` — session ziyaret sayacı (cookie)
- `/api/secure` — KeyAuth korumalı endpoint
- Redis storage + uygun extractor config

v2 KeyLookup kullanan eski bir config snippet'ini v3'e çevirerek migration notu ekle.

---

## Sonraki Ders

→ [Bölüm 3 — Ders 3.1.1 — Middleware kavramı](../bolum-03/01-01-middleware-kavrami-araya-giren-fonksiyon-analojisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
