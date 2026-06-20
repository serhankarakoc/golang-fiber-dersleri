# Ders 6.1 — `app.Test()` ve TestConfig — Sunucu Olmadan Test

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Bölüm 4–5 (handler, middleware, routing)

---

## 1. Bu Nedir?

Fiber uygulamanızı **gerçek bir TCP portu açmadan** test etmenizi sağlayan yerleşik mekanizma `app.Test()` metodudur.

Normal akışta sunucu şöyle çalışır:

```
İstemci → HTTP isteği → :8080 portu → Fiber router → Handler → Yanıt
```

Test akışında port yoktur:

```
Test kodu → app.Test(istek) → Fiber router → Handler → Yanıt (bellek içi)
```

`fiber.TestConfig` ise bu test isteğinin **timeout**, **redirect takibi** ve **TLS** gibi davranışlarını kontrol eder.

```go
type TestConfig struct {
    Timeout      time.Duration // varsayılan: 1 saniye
    FollowRedirects bool
    TLSConfig    *tls.Config
}
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

| Sorun | `app.Test()` çözümü |
|-------|---------------------|
| Port çakışması (8080 meşgul) | Port açılmaz |
| Yavaş testler (sunucu başlat/durdur) | Milisaniyeler içinde biter |
| CI ortamında rastgele port yönetimi | Gerek kalmaz |
| Paralel testler birbirini bozar | Her test kendi `fiber.App` örneğini kullanır |

Üretimde HTTP sunucusu açmadan handler mantığını doğrulamak, **birim testin temel taşıdır**. Gerçek ağ katmanı integration/E2E testlerine kalır.

---

## 3. Nasıl Yapılır?

### Adım 1 — Minimal health testi

```go
// internal/handler/health_test.go
package handler_test

import (
    "io"
    "net/http/httptest"
    "testing"

    "github.com/gofiber/fiber/v3"
)

func TestHealthEndpoint(t *testing.T) {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"status": "ok"})
    })

    req := httptest.NewRequest("GET", "/health", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatalf("app.Test hatası: %v", err)
    }
    defer resp.Body.Close()

    if resp.StatusCode != fiber.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }

    body, _ := io.ReadAll(resp.Body)
    if string(body) != `{"status":"ok"}` {
        t.Fatalf("beklenmeyen gövde: %s", body)
    }
}
```

### Adım 2 — TestConfig ile timeout

Yavaş bir handler'ı test ederken varsayılan 1 saniyelik timeout yetmeyebilir:

```go
func TestSlowHandlerWithConfig(t *testing.T) {
    app := fiber.New()
    app.Get("/slow", func(c fiber.Ctx) error {
        time.Sleep(2 * time.Second)
        return c.SendString("done")
    })

    cfg := fiber.TestConfig{Timeout: 5 * time.Second}
    resp, err := app.Test(httptest.NewRequest("GET", "/slow", nil), cfg)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != 200 {
        t.Fatalf("status: %d", resp.StatusCode)
    }
}
```

### Adım 3 — POST + JSON gövdesi

```go
func TestCreateUser(t *testing.T) {
    app := setupTestApp() // router'ınızı kuran yardımcı fonksiyon

    payload := `{"email":"ali@test.com","name":"Ali"}`
    req := httptest.NewRequest("POST", "/api/users", strings.NewReader(payload))
    req.Header.Set("Content-Type", "application/json")

    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != fiber.StatusCreated {
        t.Fatalf("beklenen 201, gelen %d", resp.StatusCode)
    }
}
```

### Adım 4 — Test yardımcı fonksiyonu (DRY)

```go
// testutil/http.go
package testutil

func DoRequest(t *testing.T, app *fiber.App, method, path string, body io.Reader) *http.Response {
    t.Helper()
    req := httptest.NewRequest(method, path, body)
    resp, err := app.Test(req, fiber.TestConfig{Timeout: 3 * time.Second})
    if err != nil {
        t.Fatalf("%s %s: %v", method, path, err)
    }
    return resp
}
```

### Çalıştırma

```powershell
go test ./internal/handler/... -v -count=1
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Bölüm 5'teki bir handler'ınız için `app.Test()` ile GET ve POST testi yazın.
2. Timeout'u kasıtlı olarak 100 ms yapın; yavaş handler'da hata aldığınızı doğrulayın.
3. `FollowRedirects: true` ile 302 dönen bir route test edin.
4. Sonuçları `notlarim/6.1.md` dosyasına kaydedin.

---

## 5. Sık Yapılan Hatalar

| Hata | Sonuç | Çözüm |
|------|-------|-------|
| `resp.Body.Close()` unutmak | Test sızıntısı | `defer resp.Body.Close()` kullan |
| Global `fiber.App` paylaşmak | Testler birbirini etkiler | Her testte `fiber.New()` |
| Gerçek DB bağlantısı | Yavaş, kırılgan test | Mock repo veya testcontainers (Ders 6.6) |
| `t.Fatal` sonrası cleanup yok | Kaynak sızıntısı | `t.Cleanup()` kullan |
| JSON karşılaştırmada boşluk farkı | Yanlış fail | `json.Unmarshal` ile struct karşılaştır |

---

## 6. Mini Quiz

**S1:** `app.Test()` gerçek TCP portu açar mı?  
**S2:** `TestConfig.Timeout` varsayılan değeri nedir?  
**S3:** Handler testinde neden `httptest.NewRequest` kullanılır?  
**S4:** Paralel testlerde global app neden tehlikelidir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; istek bellek içinde işlenir, ağ katmanı devre dışıdır.  
**C2:** 1 saniye (`time.Second`).  
**C3:** Standart `http.Request` oluşturur; method, path, header ve body kontrolü sağlar.  
**C4:** Route/middleware state'i testler arasında paylaşılır; race ve yanlış sonuç oluşur.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `internal/handler/user_handler_test.go` dosyasında en az 3 test yaz:

- `GET /users/:id` — 200 ve 404 senaryosu
- `POST /users` — geçerli JSON → 201
- `POST /users` — bozuk JSON → 400

**Başarı kriteri:** `go test ./... -v` yeşil geçmeli; hiçbir test gerçek port dinlememeli.

---

## Sonraki Ders

→ [Ders 6.2 — Test timeout ve `-race` bayrağı](06-02-test-timeout-ve-race-bayragi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
