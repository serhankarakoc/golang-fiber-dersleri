# Ders 3.4.7 — Static / Filesystem

🟡 **Seviye** | **Süre:** ~30 dk | **Modül:** Modül 3.4 | **Ön koşul:** Ders 3.4.6

---

## 1. Bu Nedir?

**Static / Filesystem**: Statik dosya sunumu; embed.FS destekli.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Ölçek, güvenilirlik ve operasyonel görünürlük için altyapı middleware'leri prod stack'in parçasıdır.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/static
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/static"
)

func main() {
    app := fiber.New()
    // Static / Filesystem
    app.Use(app.Use("/public", static.New("./public", static.Config{MaxAge: 3600})))
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `MaxAge` | Cache-Control max-age | 0 |
| `Browse` | Dizin listeleme | false |
| `Download` | Content-Disposition | false |
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-4-7 -Force
cd alistirmalar/ders-3-4-7
go mod init ders-3-4-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Static / Filesystem** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Prod'da memory storage | Redis gibi paylaşımlı store |
| Timeout çok kısa | p99 latency'ye göre ayarla |
| Healthcheck'i auth'a kapatma | K8s probe muaf tut |

---

## 6. Mini Quiz

**S1:** Static / Filesystem ne yapar?
**S2:** Storage neden önemli?
**S3:** Healthcheck türleri?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Statik dosya sunumu; embed.FS destekli
**C2:** Prefork'ta paylaşımlı state
**C3:** Liveness, readiness, startup

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Static / Filesystem ile mini demo; README'ye config tablosu ekle.

---

## Sonraki Ders

→ [Ders 3.4.8](04-08-sse.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
