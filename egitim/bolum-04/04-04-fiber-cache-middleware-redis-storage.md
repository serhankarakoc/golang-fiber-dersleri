# Ders 4.4.4 — Fiber cache middleware + Redis storage

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.4.3

---

## 1. Bu Nedir?

Fiber **cache middleware**, GET yanıtlarını otomatik cache'ler. Redis storage ile multi-instance paylaşımlı cache olur.

TaskFlow: public task listesi kısa süre cache'lenebilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Handler seviyesinde manuel cache tekrarlıdır. Middleware ile route bazlı TTL tanımlanır.

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3/middleware/cache"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host:     "localhost",
    Port:     6379,
    Database: 0,
    Prefix:   "taskflow:http:",
})

app.Use(cache.New(cache.Config{
    Storage:      store,
    Expiration:   30 * time.Second,
    CacheControl: true,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.Method() + c.Path() + c.Request().URI().QueryString()
    },
}))

// Sadece belirli route
app.Get("/v1/tasks/public", cache.New(cache.Config{
    Storage:    store,
    Expiration: 60 * time.Second,
}), taskH.ListPublic)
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
mkdir alistirmalar/ders-4-4-4 -Force
cd alistirmalar/ders-4-4-4
go mod init ders-4-4-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Fiber cache middleware + Redis storage** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| POST/PUT cache'lemek | Sadece idempotent GET |
| Auth'lu yanıtı global cache | Kullanıcı bazlı key veya cacheleme |
| In-memory cache multi-pod'da | Redis storage kullan |
| Çok uzun TTL | Stale list riski |

---

## 6. Mini Quiz

**S1:** KeyGenerator ne?

**S2:** Neden Redis storage?

**S3:** Cache-Control header?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Cache key'i istekten üretir
**C2:** Pod'lar arası paylaşım
**C3:** CDN/browser hint

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Public task list route'una 60s cache middleware ekle; X-Cache-Hit custom header ile hit göster.

---

## Sonraki Ders

→ [Ders 4.4.5 — Session store](04-05-session-store-olarak-redis.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
