# Ders 4.4.6 — Rate limiter store olarak Redis

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.4.5

---

## 1. Bu Nedir?

**Rate limiting**, istemci/IP başına istek sayısını sınırlar. Redis store ile tüm pod'lar aynı sayacı görür.

TaskFlow: login endpoint brute-force koruması — 5 istek/dk/IP.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

DDoS ve credential stuffing saldırılarını yavaşlatır. API adil kullanım sağlar.

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3/middleware/limiter"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host: "localhost", Port: 6379, Prefix: "taskflow:rl:",
})

app.Use(limiter.New(limiter.Config{
    Storage:    store,
    Max:        100,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.IP()
    },
}))

app.Post("/v1/auth/login", limiter.New(limiter.Config{
    Storage:    store,
    Max:        5,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return "login:" + c.IP()
    },
}), authH.Login)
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

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-4-6 -Force
cd alistirmalar/ders-4-4-6
go mod init ders-4-4-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Rate limiter store olarak Redis** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| In-memory limiter multi-pod | Redis store şart |
| Tüm API'ye agresif limit | Route bazlı farklı limit |
| IP behind proxy yanlış | X-Forwarded-For trusted proxy |
| 429 mesajı belirsiz | Retry-After ve envelope |

---

## 6. Mini Quiz

**S1:** 429 ne?

**S2:** KeyGenerator IP neden?

**S3:** Redis store neden?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Too Many Requests
**C2:** IP bazlı throttle
**C3:** Distributed counter

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Authenticated user için user_id bazlı rate limit; anonymous için IP bazlı.

---

## Sonraki Ders

→ [Ders 4.4.7 — TTL stratejileri](04-07-ttl-ve-invalidation-stratejileri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
