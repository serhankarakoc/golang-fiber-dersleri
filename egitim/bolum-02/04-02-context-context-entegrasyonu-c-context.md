# Ders 2.4.2 — context.Context entegrasyonu — c.Context()

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.1

---

## 1. Bu Nedir?

`c.Context()`, isteğe bağlı Go `context.Context` döndürür; iptal, deadline ve değer taşıma bu kanaldan yapılır.

Fiber v3, stdlib ekosistemiyle (DB, gRPC, HTTP client) uyum için bu köprüyü sağlar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Uzun süren işlerde istemci bağlantıyı kestiğinde gereksiz CPU harcamasını önlersin.
Timeout/deadline tek noktadan yönetilir; goroutine leak riski azalır.

---

## 3. Nasıl Yapılır?

```go
import (
    "context"
    "time"

    "github.com/gofiber/fiber/v3"
)

app.Get("/slow", func(c fiber.Ctx) error {
    ctx := c.Context()
    select {
    case <-time.After(2 * time.Second):
        return c.SendString("tamam")
    case <-ctx.Done():
        return ctx.Err()
    }
})

// Middleware ile deadline ekleme
app.Use(func(c fiber.Ctx) error {
    ctx, cancel := context.WithTimeout(c.Context(), 3*time.Second)
    defer cancel()
    c.SetContext(ctx)
    return c.Next()
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

1. `/slow` endpoint'ini normal çağır; 200 bekle.
2. İsteği erken iptal et (`curl --max-time 1`); `context canceled` benzeri hata gözlemle.
3. Timeout middleware ile 3 saniyeden uzun handler'da 408/500 davranışını incele.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `context.Background()` ile DB sorgusu yapmak | Her zaman `c.Context()` veya türevini kullan |
| Cancel fonksiyonunu defer etmemek | WithTimeout/WithCancel sonrası `defer cancel()` şart |

---

## 6. Mini Quiz

**S1:** `c.Context()` ne sağlar?

**S2:** Timeout middleware nereye konmalı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İstek iptali, deadline ve değer taşıma
**C2:** Route handler'larından önce, global veya grup seviyesinde

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

DB veya mock sleep çağrısını `c.Context()` ile sarmala; istemci iptalinde işin durduğunu logla.

---

## Sonraki Ders

→ [Ders 2.4.3 — Params, Query okuma](04-03-request-okuma-params-allparams-query-queries.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
