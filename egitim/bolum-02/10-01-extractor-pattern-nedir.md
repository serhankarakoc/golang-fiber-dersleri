# Ders 2.10.1 — Extractor pattern nedir?

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.9.4

---

## 1. Bu Nedir?

**Extractor pattern**, Fiber v3 middleware'lerinin HTTP isteğinden değer (token, oturum ID, API anahtarı) çıkarmak için kullandığı ortak desendir. Kod `github.com/gofiber/fiber/v3/extractors` paketinde yaşar.

Her extractor şu yapıyı taşır:

```go
type Extractor struct {
    Extract    func(fiber.Ctx) (string, error)
    Key        string
    Source     Source   // Header, Cookie, Query, Form...
    AuthScheme string   // FromAuthHeader için
    Chain      []Extractor
}
```

Middleware config'inde `Extractor` alanına bir veya zincirlenmiş extractor verilir; middleware "değeri nereden alacağım?" sorusunu kendisi çözmez.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

v2'de her middleware kendi `KeyLookup` string formatını kullanıyordu (`"cookie:token"`, `"header:X-Key"`). v3'te:

- Kod tekrarı azaldı
- KeyAuth, Session, CSRF aynı extractor'ları paylaşır
- Güvenlik kuralları (RFC 6750 Bearer doğrulaması vb.) tek yerde uygulanır
- `Chain` ile fallback sırası standartlaştı

---

## 3. Nasıl Yapılır?

### Temel extractor türleri

```go
import "github.com/gofiber/fiber/v3/extractors"

extractors.FromAuthHeader("Bearer")  // Authorization: Bearer <token>
extractors.FromHeader("X-API-Key")
extractors.FromCookie("session_id")
extractors.FromQuery("api_key")
extractors.FromForm("_csrf")
extractors.FromParam("id")
extractors.FromCustom("kaynak", func(c fiber.Ctx) (string, error) { ... })
extractors.Chain(ex1, ex2, ex3)       // sırayla dene
```

### KeyAuth ile minimal kullanım

```go
package main

import (
    "crypto/subtle"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/extractors"
    "github.com/gofiber/fiber/v3/middleware/keyauth"
)

const gizliAnahtar = "dogru-at-anahtar"

func main() {
    app := fiber.New()

    app.Use(keyauth.New(keyauth.Config{
        Extractor: extractors.FromHeader("X-API-Key"),
        Validator: func(c fiber.Ctx, key string) (bool, error) {
            return subtle.ConstantTimeCompare([]byte(key), []byte(gizliAnahtar)) == 1, nil
        },
    }))

    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Kimlik dogrulandi")
    })

    app.Listen(":3000")
}
```

Test:

```bash
curl -H "X-API-Key: dogru-at-anahtar" http://localhost:3000
# Kimlik dogrulandi

curl http://localhost:3000
# 401 Missing or invalid API Key
```

### Chain davranışı

```go
tokenExt := extractors.Chain(
    extractors.FromAuthHeader("Bearer"), // önce header
    extractors.FromCookie("token"),      // sonra cookie
    extractors.FromQuery("token"),       // en son query
)
// İlk başarılı (boş olmayan, hatasız) sonuç döner
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. KeyAuth + `FromHeader("X-API-Key")` örneğini çalıştır.
2. Yanlış anahtar ve eksik header ile 401 al.
3. `Chain` ile header yokken cookie'den okumayı dene.
4. v2 `KeyLookup: "cookie:token"` → v3 `FromCookie("token")` eşlemesini not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| v2 `KeyLookup` string kullanmak | v3 `extractors.From*` fonksiyonları |
| Extractor vermeden KeyAuth kullanmak | Varsayılan `FromAuthHeader("Bearer")` — bilinçli seç |
| Chain sırasını güvenlikten bağımsız koymak | Güvenli kaynak (header) önce, query en son |
| `FromCustom` ile kaynak bilgisini kaybetmek | Mümkünse standart extractor kullan |
| Validator'da timing attack | `subtle.ConstantTimeCompare` kullan |

---

## 6. Mini Quiz

**S1:** Extractor pattern hangi pakette?

**S2:** `Chain` ilk başarılı sonuç bulunca ne yapar?

**S3:** KeyAuth varsayılan extractor'ı nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `github.com/gofiber/fiber/v3/extractors`
**C2:** Döner; sonraki extractor'ları denemez
**C3:** `extractors.FromAuthHeader("Bearer")`

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Üç kaynaktan (`Authorization Bearer`, `X-API-Key`, `api_key` query) okuyan `Chain` extractor tanımla. Her kaynağı curl ile ayrı ayrı test et.

---

## Sonraki Ders

→ [Ders 2.10.2 — Header, cookie, query, form extractor'ları](10-02-header-cookie-query-form-extractor-lari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
