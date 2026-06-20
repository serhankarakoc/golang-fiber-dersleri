# Ders 5.1.4 — SharedState ile prefork-safe durum

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.1.3; 2.6.2

---

## 1. Bu Nedir?

**SharedState**, `SharedStorage` backend üzerinden prefork-safe paylaşımlı durum sağlar. Worker process'ler aynı key space'i görür; normal `app.State()` ise process-local kalır.

Analoji: Prefork'ta her garson (worker) kendi not defterini tutar. SharedState, ortak duvar tahtasıdır — herkes aynı sayıyı görür.

---

## 2. Neden Lazım?

Prefork açıkken rate limit, global counter, distributed lock gibi ihtiyaçlar process-local State ile **bozulur**. SharedState:

- Cross-worker hit counter
- Feature flag senkronizasyonu
- Basit paylaşımlı cache metadata

Prod'da bellek yerine Redis gibi SharedStorage tercih edilir.

---

## 3. Nasıl Yapılır?

### Memory backend (geliştirme)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/storage/memory/v2"
)

func main() {
    app := fiber.New(fiber.Config{
        SharedStorage: memory.New(),
    })

    app.Get("/hits", func(c fiber.Ctx) error {
        ss := app.SharedState()
        raw, _ := ss.Get("hits")
        hits, _ := raw.(int)
        hits++
        _ = ss.Set("hits", hits)
        return c.JSON(fiber.Map{"hits": hits, "pid": c.IP()})
    })

    log.Fatal(app.Listen(":3000", fiber.ListenConfig{EnablePrefork: true}))
}
```

### Redis (üretim)

```go
import "github.com/gofiber/storage/redis/v3"

app := fiber.New(fiber.Config{
    SharedStorage: redis.New(redis.Config{
        Host: "127.0.0.1",
        Port: 6379,
    }),
    SharedStatePrefix: "myapp:",
})
```

### State vs SharedState

| API | Kapsam | Prefork-safe |
|-----|--------|--------------|
| `app.State()` | Tek process | Hayır |
| `app.SharedState()` | Tüm worker'lar | Evet (storage ile) |

Read-modify-write race için storage atomic operasyonları veya uygulama kilidi düşün.
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. Prefork + normal State ile counter dene — tutarsız sonuç al.
2. Aynı endpoint'i SharedState ile kur — tutarlı counter gör.
3. İki terminalden eşzamanlı istek at; farkı kaydet.
4. Redis backend'e geçiş planını 5 maddede yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| SharedStorage olmadan SharedState | Config.SharedStorage zorunlu |
| Race condition — read-modify-write | Atomic incr veya lock pattern |
| Dev memory store'u prod'da bırakmak | Redis/etcd gibi kalıcı backend |
| Key çakışması multi-tenant | SharedStatePrefix kullan |

---

## 6. Mini Quiz

**S1:** SharedState ne çözer?

**S2:** Hangi config gerekir?

**S3:** app.State prefork'ta güvenilir mi?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Çoklu process arası paylaşımlı durum
**C2:** SharedStorage (+ opsiyonel SharedStatePrefix)
**C3:** Hayır — process-local

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Redis SharedStorage ile cross-worker counter kur. Prefork açıkken 1000 istek sonrası counter değerini doğrula.

---

## Sonraki Ders

→ [Ders 5.1.5 — `Immutable` config — bellek kopyalama](05-01-05-immutable-config-bellek-kopyalama.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
