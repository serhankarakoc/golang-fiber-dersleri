# Ders 2.10.3 — Metadata ve güvenlik doğrulaması

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.10.2

---

## 1. Bu Nedir?

Her `extractors.Extractor` yalnızca bir `Extract` fonksiyonu değil; **metadata** taşır:

| Alan | Anlam |
|------|-------|
| `Key` | Okunan parametre/başlık/cookie adı |
| `Source` | Kaynak türü (Header, Cookie, Query, Form, Param) |
| `AuthScheme` | `FromAuthHeader` için scheme (`Bearer`) |
| `Chain` | Zincirdeki alt extractor'ların kopyası |

Bu metadata, middleware'in değerin **nereden geldiğini** bilmesini sağlar. Güvenlik kararları (loglama, uyarı, kaynak kısıtlama) buna dayanır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Aynı token farklı kaynaklarda farklı risk taşır:

- **Header:** HTTPS ile güvenli; proxy loglarına genelde düşmez
- **Cookie:** `HttpOnly`, `Secure`, `SameSite` ile korunabilir
- **Query:** URL'de kalır; sunucu logu, tarayıcı geçmişi, referrer sızıntısı
- **Form:** POST body; AJAX/API için yetersiz kalabilir

Extractor metadata'sı ve RFC 6750/9110 uyumlu `FromAuthHeader` doğrulaması, authentication bypass ve token sızıntısı risklerini azaltır.

---

## 3. Nasıl Yapılır?

### Kaynak güvenlik hiyerarşisi

```go
// Önerilen sıra: güvenliden az güvenliye
guvenliExt := extractors.Chain(
    extractors.FromAuthHeader("Bearer"), // 1 — standart
    extractors.FromHeader("X-API-Key"), // 2 — uygulama header
    extractors.FromCookie("auth_token"),  // 3 — cookie
    extractors.FromQuery("token"),          // 4 — son çare
)
```

### Metadata ile debug middleware

```go
func extractorDebug(expected extractors.Extractor) fiber.Handler {
    return func(c fiber.Ctx) error {
        val, err := expected.Extract(c)
        if err == nil && val != "" {
            log.Printf("debug: key=%q source=%v (deger loglanmadi)",
                expected.Key, expected.Source)
        }
        return c.Next()
    }
}
```

> Üretimde token değerini asla loglama.

### FromAuthHeader RFC doğrulaması

`FromAuthHeader("Bearer")` şunları reddeder (`ErrNotFound`):

- Scheme sonrası boşluk yok: `Bearertoken`
- Token içinde whitespace: `Bearer abc def`
- Geçersiz token68 karakterleri
- Ortada padding: `Bearer ab=cd`

Bu, header injection ve malformed auth bypass girişimlerini engeller.

### Güvensiz pattern'ler

```go
// ❌ API anahtarı sadece query'de
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.FromQuery("api_key"),
}))

// ✅ Header tercih
app.Use(keyauth.New(keyauth.Config{
    Extractor: extractors.FromHeader("X-API-Key"),
}))
```

```go
// ❌ Oturum ID query'de (bookmark/referrer sızıntısı)
app.Use(session.New(session.Config{
    Extractor: extractors.FromQuery("session"),
}))

// ✅ Cookie
app.Use(session.New(session.Config{
    Extractor: extractors.FromCookie("session_id"),
    CookieHTTPOnly: true,
    CookieSecure:   true,
}))
```

### FromCustom güvenlik uyarısı

```go
// Metadata kaybolur — middleware kaynak farkındalığı yapamaz
extractors.FromCustom("ozel", func(c fiber.Ctx) (string, error) {
    return c.Locals("token").(string), nil
})
```

`FromCustom` yalnızca standart extractor'lar yetmediğinde ve güvenlik etkisini değerlendirdikten sonra kullan.

### HTTPS ve cookie bayrakları

```go
app.Use(session.New(session.Config{
    Extractor:         extractors.FromCookie("__Host-session_id"),
    CookieSecure:      true,  // HTTPS zorunlu
    CookieHTTPOnly:    true,  // XSS koruması
    CookieSameSite:    "Lax", // CSRF azaltma
}))
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Aynı token'ı header vs query ile gönder; sunucu access log'unda query'nin göründüğünü doğrula.
2. Geçersiz Bearer formatları listesini `FromAuthHeader` ile test et.
3. Chain metadata'sında ilk başarılı extractor'ın `Key` ve `Source` değerlerini debug middleware ile yazdır.
4. `CookieSecure: false` + HTTPS olmayan ortamda cookie davranışını gözlemle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Query'de API key | Header veya Authorization Bearer |
| Token'ı log'a yazmak | Sadece var/yok bilgisi logla |
| HTTPS olmadan auth | TLS zorunlu kıl |
| FromCustom'ı varsayılan sanmak | Standart extractor + Chain tercih et |
| CSRF sadece form | Header-first Chain kullan |

---

## 6. Mini Quiz

**S1:** Extractor metadata'sında `Source` ne sağlar?

**S2:** Query parametresinde token taşımanın iki riski?

**S3:** `FromAuthHeader("")` (boş scheme) ne zaman kullanılır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Değerin HTTP isteğinin hangi bölümünden okunduğunu
**C2:** Sunucu/proxy loglarına düşme; tarayıcı geçmişi/referrer sızıntısı
**C3:** Ham Authorization header okuma; RFC token68 doğrulaması yapılmaz

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Güvenlik notları içeren bir `extractor-policy.md` yaz: hangi middleware hangi extractor sırasını kullanmalı (KeyAuth, Session, CSRF). Her biri için "yap" ve "yapma" maddeleri ekle.

---

## Sonraki Ders

→ [Ders 2.10.4 — Session ve KeyAuth'ta extractor kullanımı](10-04-session-ve-keyauth-ta-extractor-kullanimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
