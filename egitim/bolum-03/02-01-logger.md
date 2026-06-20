# Ders 3.2.1 — Logger

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.2 | **Ön koşul:** Ders 3.1.7

---

## 1. Bu Nedir?

**Logger middleware**, her HTTP isteğinin method, path, status, latency gibi alanlarını access log olarak yazar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Üretimde sorun giderme, SLA takibi ve güvenlik denetimi için **istek izi** şarttır. Logger genelde stack'in en üst katmanlarındadır.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/logger
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"

    "github.com/gofiber/contrib/fiberzap/v2"
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/log"
    "github.com/gofiber/fiber/v3/middleware/logger"
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

func main() {
    app := fiber.New()

    // Request ID — logger tag ${requestid} için önce kaydet
    app.Use(requestid.New())

    // DefaultFormat (varsayılan)
    app.Use(logger.New())

    // CommonFormat (Apache CLF)
    app.Use(logger.New(logger.Config{Format: logger.CommonFormat}))

    // JSON format + health check loglama atlama (Skip)
    app.Use(logger.New(logger.Config{
        Format: logger.JSONFormat,
        Skip: func(c fiber.Ctx) bool {
            return c.Path() == "/health"
        },
    }))

    // CombinedFormat + renk zorla (ForceColors)
    app.Use(logger.New(logger.Config{
        Format:      logger.CombinedFormat,
        ForceColors: true,
    }))

    // AllLogger (Zap) + LoggerToWriter — fiber/v3/log arayüzü
    zap := fiberzap.NewLogger(fiberzap.LoggerConfig{
        ExtraKeys: []string{"request_id"},
    })
    log.SetLogger(zap)
    app.Use(logger.New(logger.Config{
        Stream: logger.LoggerToWriter(zap, log.LevelInfo),
        Format: "${requestid} ${status} ${method} ${path}\n",
    }))

    app.Get("/health", func(c fiber.Ctx) error {
        return c.SendStatus(fiber.StatusOK)
    })
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `Next` | Middleware'i tamamen atla | `nil` |
| `Skip` | Log yazmayı atla (handler yine çalışır) | `nil` |
| `Format` | Log şablonu; `DefaultFormat`, `CommonFormat`, `CombinedFormat`, `JSONFormat`, `ECSFormat` | DefaultFormat |
| `Stream` | Log hedefi (`io.Writer`) | os.Stdout |
| `TimeFormat` | Zaman formatı | 15:04:05 |
| `TimeZone` | Saat dilimi | Local |
| `TimeInterval` | Zaman damgası yenileme aralığı | 500ms |
| `DisableColors` | Renkleri kapat | false |
| `ForceColors` | Terminal değilken de renk | false |
| `Done` | Log yazıldıktan sonra callback | `nil` |
| `CustomTags` | Özel `${tag}` fonksiyonları | `nil` |
| `LoggerFunc` | Özel log render fonksiyonu | defaultLoggerInstance |

**AllLogger:** `github.com/gofiber/fiber/v3/log` paketindeki arayüz; `log.SetLogger(zap)` ve `logger.LoggerToWriter(zap, level)` ile middleware'e bağlanır.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-2-1 -Force
cd alistirmalar/ders-3-2-1
go mod init ders-3-2-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Logger** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Logger'ı route'lardan sonra kaydetmek | Route'lardan **önce** `app.Use(logger.New())` |
| requestid'den sonra logger | `requestid` önce, `${requestid}` tag'i için |
| Generic empty middleware kullanmak | `logger.New(logger.Config{...})` kullan |

---

## 6. Mini Quiz

**S1:** `Skip` ile `Next` farkı?
**S2:** `JSONFormat` ne sağlar?
**S3:** AllLogger ne işe yarar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Skip log yazmaz; Next middleware'i tamamen atlar
**C2:** Yapılandırılmış log satırları
**C3:** Zap/Zerolog gibi logları Fiber ile entegre eder

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Logger middleware'ini projene ekle; config tablosundan 2 alanı değiştirip davranış farkını yaz.

---

## Sonraki Ders

→ [Ders 3.2.2](02-02-recover.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
