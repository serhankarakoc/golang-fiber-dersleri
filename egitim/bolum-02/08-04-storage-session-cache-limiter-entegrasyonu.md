# Ders 2.8.4 — Storage + session/cache/limiter entegrasyonu

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.8.3

---

## 1. Bu Nedir?

Fiber'da oturum (`session`), HTTP önbellek (`cache`) ve hız sınırlama (`limiter`) middleware'leri `Config.Storage` alanı üzerinden `fiber.Storage` kabul eder. Tek bir Redis instance'ını üç middleware'e birden verebilirsin; her biri kendi anahtar önekini kullanır.

Bu ders, storage'ın middleware katmanına nasıl takıldığını gösterir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Bellek storage tek process'te çalışır; iki pod arkasında oturum kaybolur ve rate limit sayaçları birbirinden habersiz kalır. Paylaşımlı Redis (veya PostgreSQL) ile:

- Kullanıcı hangi pod'a düşerse düşsün oturumu devam eder
- Rate limit tüm instance'larda ortaktır
- Cache yanıtları pod'lar arası paylaşılabilir

---

## 3. Nasıl Yapılır?

### Tam entegrasyon örneği

```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/extractors"
    "github.com/gofiber/fiber/v3/middleware/cache"
    "github.com/gofiber/fiber/v3/middleware/limiter"
    "github.com/gofiber/fiber/v3/middleware/session"
    "github.com/gofiber/storage/redis/v3"
)

func main() {
    store := redis.New(redis.Config{
        Host: "127.0.0.1",
        Port: 6379,
    })
    defer store.Close()

    app := fiber.New()

    // Oturum — storage zorunlu değil (varsayılan memory), prod'da Redis
    app.Use(session.New(session.Config{
        Storage:        store,
        IdleTimeout:    30 * time.Minute,
        AbsoluteTimeout: 24 * time.Hour,
        CookieSecure:   false, // prod'da true
        CookieHTTPOnly: true,
        Extractor:      extractors.FromCookie("session_id"),
    }))

    // Rate limit — dağıtık ortamda storage şart
    app.Use(limiter.New(limiter.Config{
        Max:        20,
        Expiration: time.Minute,
        Storage:    store,
    }))

    // HTTP cache — pahalı endpoint'leri önbellekle
    app.Use(cache.New(cache.Config{
        Storage:    store,
        Expiration: 5 * time.Minute,
        CacheHeader: true,
    }))

    app.Get("/", func(c fiber.Ctx) error {
        sess := session.FromContext(c)
        visits, _ := sess.Get("visits").(int)
        visits++
        sess.Set("visits", visits)
        return c.JSON(fiber.Map{"ziyaret": visits})
    })

    log.Fatal(app.Listen(":3000"))
}
```

### Sadece belirli route'larda cache

```go
app.Get("/rapor",
    cache.New(cache.Config{
        Storage:    store,
        Expiration: time.Hour,
        Next: func(c fiber.Ctx) bool {
            return c.Query("nocache") == "1"
        },
    }),
    raporHandler,
)
```

### Limiter — IP bazlı anahtar

```go
app.Use(limiter.New(limiter.Config{
    Max:        100,
    Expiration: time.Minute,
    Storage:    store,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.IP()
    },
}))
```

### Ortam bazlı storage fabrikası

```go
func middlewareStack() []fiber.Handler {
    store := newStorage() // 2.8.1'deki fabrika

    return []fiber.Handler{
        session.New(session.Config{Storage: store}),
        limiter.New(limiter.Config{Max: 50, Expiration: time.Minute, Storage: store}),
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Redis olmadan `memory` storage ile uygulamayı çalıştır; temel akışı gör.
2. Redis'e geç; iki terminalden aynı IP ile istek at, limit sayacının paylaşıldığını doğrula.
3. `/rapor?nocache=1` ile cache bypass'ı test et.
4. Oturum cookie'siyle farklı route'larda `visits` sayacının arttığını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Limiter'da storage vermemek (çok pod) | Her instance kendi sayacını tutar; Redis ekle |
| Session `AbsoluteTimeout < IdleTimeout` | Absolute ≥ Idle olmalı; aksi halde panic |
| Cache'i POST/PUT'e uygulamak | Cache genelde idempotent GET için |
| Aynı Redis DB'de anahtar çakışması endişesi | Middleware'ler dahili prefix kullanır; yine de `Database` ayırabilirsin |
| `CookieSecure: false` ile prod'a çıkmak | HTTPS'te `true` yap |

---

## 6. Mini Quiz

**S1:** Üç pod'lu cluster'da rate limit tutarlılığı için ne gerekir?

**S2:** Session middleware varsayılan storage'ı nedir?

**S3:** Cache middleware'de `Next` fonksiyonu ne işe yarar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Paylaşımlı storage (Redis vb.)
**C2:** Bellek (`memory.New()`)
**C3:** `true` dönerse cache atlanır (bypass)

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Redis storage ile session + limiter + cache içeren mini API yaz. `/health` cache'siz, `/api/data` 5 dk cache'li, tüm route'lar dakikada 30 istekle sınırlı olsun.

---

## Sonraki Ders

→ [Ders 2.8.5 — context.Context destekli storage metodları](08-05-context-context-destekli-storage-metodlari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
