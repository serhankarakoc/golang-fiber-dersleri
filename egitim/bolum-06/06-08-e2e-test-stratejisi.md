# Ders 6.8 — E2E Test Stratejisi

🟡 **Seviye:** Orta–İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 6.6–6.7

---

## 1. Bu Nedir?

**E2E (End-to-End) test**, kullanıcının gördüğü tam akışı doğrular: HTTP isteği → API → DB → yanıt. Gerçek TCP portu, gerçek (veya container) veritabanı kullanılır.

```
Birim test     : Handler + mock service
Integration    : Repository + gerçek PostgreSQL
E2E test       : Tüm stack + HTTP client → localhost:8080
```

E2E az sayıda, kritik user journey'lere odaklanır: kayıt → login → sipariş → ödeme.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Birim ve integration testler bileşenleri doğrular; **wire-up hatalarını** kaçırabilir:

- Yanlış route prefix (`/api/v1` vs `/api/v2`)
- Middleware sırası prod'da farklı
- Env variable eksik → servis nil pointer
- CORS prod'da farklı origin

E2E, deploy öncesi son güvenlik ağıdır.

---

## 3. Nasıl Yapılır?

### Test sunucusu başlatma

```go
// e2e/setup_test.go
//go:build e2e

package e2e_test

import (
    "context"
    "net"
    "net/http"
    "os"
    "testing"
    "time"
)

var baseURL string

func TestMain(m *testing.M) {
    // Docker compose veya testcontainers ile DB hazırla
    app := bootstrap.NewApp(testConfig())
    ln, err := net.Listen("tcp", "127.0.0.1:0")
    if err != nil {
        panic(err)
    }

    go app.Listen(ln.Addr().String())

    // Sunucu hazır olana kadar bekle
    baseURL = "http://" + ln.Addr().String()
    waitForReady(baseURL+"/health", 10*time.Second)

    code := m.Run()

    app.Shutdown(context.Background())
    os.Exit(code)
}

func waitForReady(url string, timeout time.Duration) {
    deadline := time.Now().Add(timeout)
    for time.Now().Before(deadline) {
        resp, err := http.Get(url)
        if err == nil && resp.StatusCode == 200 {
            resp.Body.Close()
            return
        }
        time.Sleep(100 * time.Millisecond)
    }
    panic("sunucu hazır değil: " + url)
}
```

### E2E senaryo — kullanıcı kaydı akışı

```go
func TestE2E_UserRegistrationFlow(t *testing.T) {
    client := &http.Client{Timeout: 5 * time.Second}

    // 1. Kayıt
    regBody := `{"email":"e2e@test.com","password":"SecurePass1!","name":"E2E User"}`
    resp, err := client.Post(baseURL+"/api/v1/auth/register", "application/json", strings.NewReader(regBody))
    if err != nil {
        t.Fatal(err)
    }
    defer resp.Body.Close()
    if resp.StatusCode != http.StatusCreated {
        body, _ := io.ReadAll(resp.Body)
        t.Fatalf("register: %d %s", resp.StatusCode, body)
    }

    // 2. Login
    loginBody := `{"email":"e2e@test.com","password":"SecurePass1!"}`
    resp, err = client.Post(baseURL+"/api/v1/auth/login", "application/json", strings.NewReader(loginBody))
    if err != nil {
        t.Fatal(err)
    }
    defer resp.Body.Close()

    var loginResp struct {
        Token string `json:"token"`
    }
    json.NewDecoder(resp.Body).Decode(&loginResp)
    if loginResp.Token == "" {
        t.Fatal("token boş")
    }

    // 3. Korumalı endpoint
    req, _ := http.NewRequest("GET", baseURL+"/api/v1/me", nil)
    req.Header.Set("Authorization", "Bearer "+loginResp.Token)
    resp, err = client.Do(req)
    if err != nil {
        t.Fatal(err)
    }
    defer resp.Body.Close()
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("me: %d", resp.StatusCode)
    }
}
```

### E2E strateji tablosu

| Katman | Ne test edilir | Kaç test |
|--------|----------------|----------|
| Smoke | `/health`, `/ready` | 2–3 |
| Critical path | Auth, core CRUD | 5–10 |
| Edge case | Birim testte | 0 E2E |

### CI entegrasyonu

```yaml
# e2e job — docker compose up + go test -tags=e2e
services:
  postgres:
    image: postgres:16-alpine
  api:
    build: .
    depends_on: [postgres]
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Projeniz için 1 smoke + 1 critical path E2E testi yazın.
2. `TestMain` ile sunucu lifecycle yönetin.
3. Test verisini her koşuda temizleyin (truncate veya fresh DB).
4. Notları `notlarim/6.8.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Çok fazla E2E (yavaş CI) | Sadece kritik journey |
| Testler arası paylaşımlı state | Her test bağımsız veri |
| Sunucu hazır olmadan istek | Health check retry loop |
| Hardcoded port 8080 | `:0` ile random port |
| Flaky timeout | `client.Timeout` + generous startup wait |

---

## 6. Mini Quiz

**S1:** E2E test birim testten temel farkı nedir?  
**S2:** `TestMain` ne işe yarar?  
**S3:** E2E test sayısı neden sınırlı tutulmalı?  
**S4:** Smoke test nedir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tüm stack gerçek HTTP + gerçek bağımlılıklarla uçtan uca test edilir.  
**C2:** Paket testleri öncesi/sonrası global setup/teardown (sunucu, DB).  
**C3:** Yavaş, bakım maliyeti yüksek; detay birim/integration'da kalır.  
**C4:** Deploy sonrası sistemin ayakta olduğunu doğulayan minimal test (`/health`).

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `e2e/` klasöründe 3 E2E test: health smoke, user CRUD flow, unauthorized 401. GitHub Actions'ta ayrı job (Ders 6.15 ile birleştir).

---

## Sonraki Ders

→ [Ders 6.9 — Test coverage hedefi (%80+)](06-09-test-coverage-hedefi-80.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
