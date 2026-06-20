# Ders 6.4 — Middleware Birim Testi

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.3

---

## 1. Bu Nedir?

**Middleware**, istek handler'a ulaşmadan önce (veya yanıt dönerken) çalışan ara katmandır:

```
İstek → [Auth] → [Logger] → [RateLimit] → Handler → Yanıt
                ← middleware zinciri ←
```

Middleware birim testi, bu ara katmanın **tek başına** doğru davranıp davranmadığını kontrol eder: isteği kesiyor mu (`c.Next()` çağırmıyor), header ekliyor mu, status code değiştiriyor mu?
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Middleware hataları tüm route'ları etkiler. Auth middleware'deki bir bug:

- Tüm API'yi açık bırakır (güvenlik)
- Veya tüm istekleri 401 döndürür (outage)

Handler testleri middleware'i atlayabilir; middleware'in kendi testi şarttır.

---

## 3. Nasıl Yapılır?

### Test edilecek middleware — API Key

```go
// internal/middleware/apikey.go
package middleware

func APIKey(validKey string) fiber.Handler {
    return func(c fiber.Ctx) error {
        key := c.Get("X-API-Key")
        if key == "" || key != validKey {
            return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{
                "error": "geçersiz api key",
            })
        }
        return c.Next()
    }
}
```

### Middleware testi — dummy handler ile

```go
func TestAPIKeyMiddleware(t *testing.T) {
    app := fiber.New()

    // Korunan route
    app.Use(middleware.APIKey("secret-123"))
    app.Get("/protected", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })

    tests := []struct {
        name       string
        header     string
        wantStatus int
        wantBody   string
    }{
        {"geçerli key", "secret-123", 200, "ok"},
        {"yanlış key", "wrong", 401, "geçersiz api key"},
        {"key yok", "", 401, "geçersiz api key"},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            req := httptest.NewRequest("GET", "/protected", nil)
            if tt.header != "" {
                req.Header.Set("X-API-Key", tt.header)
            }
            resp, err := app.Test(req)
            if err != nil {
                t.Fatal(err)
            }
            defer resp.Body.Close()

            if resp.StatusCode != tt.wantStatus {
                t.Fatalf("status %d, want %d", resp.StatusCode, tt.wantStatus)
            }
            body, _ := io.ReadAll(resp.Body)
            if !strings.Contains(string(body), tt.wantBody) {
                t.Fatalf("body: %s", body)
            }
        })
    }
}
```

### Logger middleware — header kontrolü

```go
func TestRequestIDMiddleware(t *testing.T) {
    app := fiber.New()
    app.Use(func(c fiber.Ctx) error {
        id := c.Get("X-Request-ID", uuid.NewString())
        c.Set("X-Request-ID", id)
        return c.Next()
    })
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendStatus(200)
    })

    resp, _ := app.Test(httptest.NewRequest("GET", "/", nil))
    defer resp.Body.Close()

    rid := resp.Header.Get("X-Request-ID")
    if rid == "" {
        t.Fatal("X-Request-ID header eksik")
    }
}
```

### Middleware sırası testi

```go
func TestMiddlewareOrder(t *testing.T) {
    var order []string

    app := fiber.New()
    app.Use(func(c fiber.Ctx) error {
        order = append(order, "first")
        return c.Next()
    })
    app.Use(func(c fiber.Ctx) error {
        order = append(order, "second")
        return c.Next()
    })
    app.Get("/", func(c fiber.Ctx) error {
        order = append(order, "handler")
        return c.SendStatus(200)
    })

    app.Test(httptest.NewRequest("GET", "/", nil))

    want := []string{"first", "second", "handler"}
    if !reflect.DeepEqual(order, want) {
        t.Fatalf("sıra %v, want %v", order, want)
    }
}
```

### `c.Next()` çağrılmadan kesilen istek

Middleware 401/403 döndürdüğünde handler **çalışmamalı**. Bunu spy handler ile doğrulayın:

```go
called := false
app.Get("/admin", func(c fiber.Ctx) error {
    called = true
    return c.SendStatus(200)
})
// auth middleware ekle...
// 401 aldıktan sonra: if called { t.Fatal("handler çağrılmamalıydı") }
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. JWT auth middleware'inizi test edin: geçerli token, expired, malformed.
2. CORS middleware'in `Access-Control-Allow-Origin` header'ını doğrulayın.
3. Middleware sırasının log/audit üzerindeki etkisini test edin.
4. Notları `notlarim/6.4.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sadece handler testi, middleware yok | Her custom middleware için ayrı test |
| Global state middleware içinde | Inject edilebilir bağımlılık kullan |
| `c.Next()` unutulması | Middleware her zaman Next veya error döndürmeli |
| Test app'inde middleware sırası prod'dan farklı | Prod router setup'ını paylaş |
| Response header testinde body okumama | Header assertion yeterli olabilir |

---

## 6. Mini Quiz

**S1:** Middleware isteği keserse `c.Next()` çağrılır mı?  
**S2:** Neden dummy handler kullanılır?  
**S3:** Middleware sırası neden test edilmeli?  
**S4:** `app.Use()` ile route-level middleware farkı testte nasıl yansır?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; erken return ile zincir kesilir, sonraki handler/middleware çalışmaz.  
**C2:** Middleware'in sonraki adıma geçip geçmediğini ve yanıtı doğrulamak için.  
**C3:** Logger → Auth → RateLimit sırası değişirse davranış tamamen değişir.  
**C4:** `Use` tüm route'lara uygulanır; `Group` veya route-level middleware sadece alt ağaca.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Rate limit middleware yaz ve test et: 5 istek OK, 6. istek 429. `X-RateLimit-Remaining` header'ını assert et. `-race` ile paralel 10 istek gönder.

---

## Sonraki Ders

→ [Ders 6.5 — Service katmanı testi — mock repository](06-05-service-katmani-testi-mock-repository.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
