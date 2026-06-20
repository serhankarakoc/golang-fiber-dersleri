# Ders 6.7 — HTTP Test — `httptest` + Fiber

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.1, 6.3

---

## 1. Bu Nedir?

Go standart kütüphanesindeki **`net/http/httptest`** paketi, HTTP istek/yanıt simülasyonu sağlar. Fiber'ın `app.Test()` metodu bu paketle birlikte çalışır.

Temel bileşenler:

| Fonksiyon | Amaç |
|-----------|------|
| `httptest.NewRequest(method, url, body)` | Sahte HTTP isteği |
| `httptest.NewRecorder()` | Handler fonksiyon testi (Fiber dışı) |
| `httptest.NewServer(handler)` | Gerçek TCP (E2E için, Ders 6.8) |

Fiber projelerinde çoğunlukla `NewRequest` + `app.Test()` kombinasyonu kullanılır.

---

## 2. Neden Lazım?

HTTP testleri API sözleşmesini kod olarak belgeler:

```go
// Bu test yaşadığı sürece:
// POST /orders → 201 + Location header
// geçersiz body → 422
```

Postman collection manuel ve unutulabilir; `httptest` testleri CI'da otomatik koşar.

---

## 3. Nasıl Yapılır?

### GET isteği

```go
req := httptest.NewRequest(http.MethodGet, "/api/v1/products?page=1", nil)
req.Header.Set("Accept", "application/json")
resp, err := app.Test(req)
```

### POST JSON

```go
body := strings.NewReader(`{"sku":"ABC-123","price":99.90}`)
req := httptest.NewRequest(http.MethodPost, "/api/v1/products", body)
req.Header.Set("Content-Type", "application/json")
req.Header.Set("Authorization", "Bearer "+testToken)
```

### Multipart form (dosya yükleme)

```go
func newMultipartRequest(t *testing.T) *http.Request {
    t.Helper()
    var buf bytes.Buffer
    w := multipart.NewWriter(&buf)

    part, err := w.CreateFormFile("file", "test.txt")
    if err != nil {
        t.Fatal(err)
    }
    part.Write([]byte("hello upload"))

    w.WriteField("description", "test dosyası")
    w.Close()

    req := httptest.NewRequest(http.MethodPost, "/upload", &buf)
    req.Header.Set("Content-Type", w.FormDataContentType())
    return req
}
```

### Yanıt assertion helper

```go
func assertJSON(t *testing.T, resp *http.Response, status int, into any) {
    t.Helper()
    defer resp.Body.Close()

    if resp.StatusCode != status {
        body, _ := io.ReadAll(resp.Body)
        t.Fatalf("status %d want %d, body: %s", resp.StatusCode, status, body)
    }

    if err := json.NewDecoder(resp.Body).Decode(into); err != nil {
        t.Fatalf("json decode: %v", err)
    }
}

// Kullanım:
var result struct {
    ID   int64  `json:"id"`
    Name string `json:"name"`
}
assertJSON(t, resp, 200, &result)
```

### Cookie ve session testi

```go
func TestLoginSetsCookie(t *testing.T) {
    app := setupApp()

    loginReq := httptest.NewRequest("POST", "/login", strings.NewReader(`{"user":"a","pass":"b"}`))
    loginReq.Header.Set("Content-Type", "application/json")
    loginResp, _ := app.Test(loginReq)

    cookies := loginResp.Cookies()
    var sessionCookie *http.Cookie
    for _, c := range cookies {
        if c.Name == "session_id" {
            sessionCookie = c
        }
    }
    if sessionCookie == nil || sessionCookie.HttpOnly != true {
        t.Fatal("HttpOnly session cookie bekleniyordu")
    }

    // Cookie ile korumalı endpoint
    protectedReq := httptest.NewRequest("GET", "/profile", nil)
    protectedReq.AddCookie(sessionCookie)
    protectedResp, _ := app.Test(protectedReq)
    if protectedResp.StatusCode != 200 {
        t.Fatalf("profile: %d", protectedResp.StatusCode)
    }
}
```

### Query string ve path param

```go
req := httptest.NewRequest("GET", "/users/42/orders?status=pending&limit=10", nil)
// Fiber route: /users/:id/orders
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Multipart upload endpoint'inizi test edin.
2. Pagination query param'larının yanıta yansımasını doğrulayın.
3. `assertJSON` helper'ını projenize ekleyin.
4. Notları `notlarim/6.7.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `Content-Type` eksik POST | Header set et |
| Body'yi iki kez okuma | `io.ReadAll` sonrası tekrar decode edilemez |
| Relative URL yanlış | Path `/api/...` ile başlamalı |
| Cookie domain/path uyuşmazlığı | Test ortamında domain kontrolünü gevşet |
| Büyük response'ta memory | Streaming handler'da `io.LimitReader` kullan |

---

## 6. Mini Quiz

**S1:** `httptest.NewRequest` gerçek ağ bağlantısı açar mı?  
**S2:** Multipart testte `FormDataContentType()` neden gerekli?  
**S3:** `resp.Cookies()` ne döndürür?  
**S4:** `app.Test()` ile `httptest.NewServer` farkı nedir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; bellek içi Request nesnesi oluşturur.  
**C2:** Boundary değerini içeren doğru Content-Type; sunucu multipart parse edebilsin.  
**C3:** Set-Cookie header'larından parse edilmiş cookie slice'ı.  
**C4:** `app.Test` port açmaz; `NewServer` gerçek TCP dinler (E2E/integration).

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `testutil/http.go` paketi oluştur: `GET`, `POST`, `POSTJSON`, `AssertStatus`, `AssertJSON` fonksiyonları. Tüm handler testlerinde kullan.

---

## Sonraki Ders

→ [Ders 6.8 — E2E test stratejisi](06-08-e2e-test-stratejisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
