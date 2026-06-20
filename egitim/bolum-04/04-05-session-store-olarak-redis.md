# Ders 4.4.5 — Session store olarak Redis

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.4.4

---

## 1. Bu Nedir?

**Session**, kullanıcı oturum verisini sunucu tarafında saklar. Redis store ile stateless API pod'ları session paylaşır.

TaskFlow admin paneli veya OAuth flash mesajları için session kullanılabilir.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

In-memory session tek pod'da kalır; load balancer arkasında kaybolur. Redis merkezi session store'dur.

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3/middleware/session"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host: "localhost", Port: 6379, Prefix: "taskflow:session:",
})

sess := session.New(session.Config{
    Storage:    store,
    CookieName: "tf_sid",
    Expiration: 24 * time.Hour,
})

app.Post("/login-form", func(c fiber.Ctx) error {
    s := sess.Get(c)
    s.Set("user_id", 42)
    if err := s.Save(); err != nil {
        return err
    }
    return c.Redirect().To("/dashboard")
})

app.Get("/dashboard", func(c fiber.Ctx) error {
    s := sess.Get(c)
    uid := s.Get("user_id")
    if uid == nil {
        return c.Redirect().To("/login")
    }
    return c.JSON(fiber.Map{"user_id": uid})
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-4-5 -Force
cd alistirmalar/ders-4-4-5
go mod init ders-4-4-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Session store olarak Redis** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| JWT API'de session zorlamak | SPA API genelde JWT; session web UI |
| Session'da hassas veri | Minimal data; token değil user_id |
| Secure/HttpOnly cookie unutmak | Production cookie flags |
| Session fixation | Login sonrası session regenerate |

---

## 6. Mini Quiz

**S1:** Session vs JWT?

**S2:** Redis store faydası?

**S3:** Expiration ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Session sunucuda; JWT istemcide taşınır
**C2:** Multi-instance paylaşım
**C3:** Session TTL

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Flash mesaj pattern: session.Set('flash', msg) + redirect; bir sonraki GET'te oku ve sil.

---

## Sonraki Ders

→ [Ders 4.4.6 — Rate limiter](04-06-rate-limiter-store-olarak-redis.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
