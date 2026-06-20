# Ders 2.10.2 — Header, cookie, query, form extractor'ları

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.10.1

---

## 1. Bu Nedir?

Fiber extractors paketi, HTTP isteğinin farklı bölümlerinden string değer okuyan hazır fonksiyonlar sunar:

| Fonksiyon | Kaynak | Örnek |
|-----------|--------|-------|
| `FromHeader(key)` | HTTP başlığı | `X-API-Key: abc` |
| `FromCookie(key)` | Cookie | `session_id=xyz` |
| `FromQuery(key)` | URL sorgu | `?token=abc` |
| `FromForm(key)` | POST form body | `_csrf=...` |
| `FromParam(key)` | Route parametresi | `/users/:id` |
| `FromAuthHeader(scheme)` | Authorization | `Bearer jwt...` |

Her biri `extractors.Extractor` döndürür; middleware config'ine doğrudan verilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Aynı token farklı istemci türlerinde farklı yerde taşınır:

- **Tarayıcı SPA:** `Authorization` header veya cookie
- **Mobil API:** Custom header (`X-API-Key`)
- **Eski entegrasyon:** Query string (dikkatli kullan)
- **HTML form:** CSRF token form alanında

Extractor'lar bu kaynak farkını middleware kodundan soyutlar.

---

## 3. Nasıl Yapılır?

### FromHeader

```go
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.FromHeader("X-API-Key"),
    Validator: validateKey,
}))
```

```bash
curl -H "X-API-Key: gizli" http://localhost:3000/api
```

### FromCookie

```go
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.FromCookie("access_token"),
    Validator: validateKey,
}))
```

```bash
curl --cookie "access_token=gizli" http://localhost:3000
```

### FromQuery

```go
// Dikkat: URL'de görünür — hassas veri için önerilmez
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.FromQuery("api_key"),
    Validator: validateKey,
}))
```

```bash
curl "http://localhost:3000?api_key=gizli"
```

### FromForm

```go
app.Use(csrf.New(csrf.Config{
    Extractor: extractors.FromForm("_csrf"),
}))
```

POST `application/x-www-form-urlencoded` veya multipart form ile `_csrf` alanı gönderilir.

### FromParam

```go
// Route parametresinden oturum veya ID (nadir)
extractor := extractors.FromParam("token")
```

### FromAuthHeader (RFC uyumlu)

```go
// Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
extractor := extractors.FromAuthHeader("Bearer")

// Ham header (doğrulama yok)
raw := extractors.FromAuthHeader("")
```

Geçerli Bearer örnekleri:

```
Bearer abc123
bearer ABC123     // scheme büyük/küçük harf duyarsız
Bearer token123=  // padding sonda OK
```

Geçersiz (ErrNotFound):

```
Bearertoken       // scheme sonrası boşluk yok
Bearer abc def    // token içinde boşluk
Bearer =abc       // padding başta
```

### Hepsini tek örnekte

```go
package main

import (
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/extractors"
    "github.com/gofiber/fiber/v3/middleware/keyauth"
)

func main() {
    app := fiber.New()

    app.Use(keyauth.New(keyauth.Config{
        Extractor: extractors.Chain(
            extractors.FromAuthHeader("Bearer"),
            extractors.FromHeader("X-API-Key"),
            extractors.FromCookie("api_token"),
            extractors.FromQuery("api_key"),
        ),
        Validator: func(c fiber.Ctx, key string) (bool, error) {
            return key == "test-anahtar", nil
        },
    }))

    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("OK")
    })

    app.Listen(":3000")
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Dört kaynağı (header, cookie, query, form) ayrı curl komutlarıyla test et.
2. `FromAuthHeader("Bearer")` ile geçerli/geçersiz token listesini dene.
3. Chain'de header dolu iken cookie'nin okunmadığını doğrula.
4. Form extractor için POST isteği at.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Header adında typo | `X-API-Key` — middleware config ile istemci aynı olmalı |
| Cookie adı case-sensitive | `session_id` ≠ `Session_ID` |
| Query'de API key (prod) | Header veya cookie tercih et |
| Form extractor ile JSON body | JSON için `FromCustom` veya header kullan |
| Bearer prefix'i token'a dahil etmek | Extractor sadece token kısmını döner |

---

## 6. Mini Quiz

**S1:** Oturum cookie'si için hangi extractor?

**S2:** `FromAuthHeader("Bearer")` geçersiz token'da ne döner?

**S3:** Chain'de ikinci extractor ne zaman çalışır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `FromCookie("session_id")` (veya özel cookie adı)
**C2:** `ErrNotFound` (RFC ihlali)
**C3:** İlk extractor boş/hatalı döndüğünde

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Her kaynak türü için ayrı curl komutu yazan bir test scripti (`test.sh` veya PowerShell) hazırla. Chain extractor ile dördünün de çalıştığını kanıtla.

---

## Sonraki Ders

→ [Ders 2.10.3 — Metadata ve güvenlik doğrulaması](10-03-metadata-ve-guvenlik-dogrulamasi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
