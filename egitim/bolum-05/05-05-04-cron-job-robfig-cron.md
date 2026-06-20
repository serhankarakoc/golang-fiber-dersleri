# Ders 5.5.4 — Cron job: `robfig/cron`

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.5.3

---

## 1. Bu Nedir?

**Cron job**, zamanlanmış tekrarlayan arka plan görevidir. `github.com/robfig/cron/v3` Go ekosisteminde standart kütüphanedir — `@daily`, `0 */6 * * *` gibi ifadeler.

Fiber uygulaması içinde ayrı goroutine'de cron scheduler çalışır.

---

## 2. Neden Lazım?

Periyodik bakım:

- Gece rapor üretimi
- Cache warm-up
- Süresi dolmuş session temizliği
- Health check ping

---

## 3. Nasıl Yapılır?

```bash
go get github.com/robfig/cron/v3
```

```go
import "github.com/robfig/cron/v3"

func main() {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error { return c.SendStatus(204) })

    c := cron.New(cron.WithSeconds()) // opsiyonel saniye alanı
    _, _ = c.AddFunc("0 0 2 * * *", func() { // her gün 02:00
        slog.Info("nightly cleanup start")
        // cleanup logic
    })
    _, _ = c.AddFunc("@every 5m", func() {
        slog.Info("metrics snapshot")
    })
    c.Start()
    defer c.Stop()

    go func() { _ = app.Listen(":3000") }()
    // main block veya signal wait
}
```

| İfade | Anlam |
|-------|-------|
| `@daily` | Gece yarısı |
| `@every 1h` | Saatlik |
| `0 */15 * * * *` | 15 dk (seconds cron) |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-5-4 -Force
cd alistirmalar/ders-5-5-4
go mod init ders-5-5-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Cron job: `robfig/cron`** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Uzun job overlap | Skip if still running mutex |
| Cron timezone belirsiz | cron.WithLocation load |
| Job HTTP handler'da | Ayrı scheduler goroutine |
| Stop unutma shutdown | defer c.Stop() |

---

## 6. Mini Quiz

**S1:** robfig/cron ne?

**S2:** @every vs crontab?

**S3:** Overlap riski?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Zamanlanmış Go fonksiyon çalıştırıcı
**C2:** @every interval; crontab wall clock
**C3:** Uzun job bir sonraki tick'i kaçırır veya üst üste biner

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

2 cron job (cleanup + snapshot) + overlap mutex; schedule tablosu README'de.

---

## Sonraki Ders

→ [Ders 5.5.5 — Message queue: NATS / RabbitMQ (giriş)](05-05-05-message-queue-nats-rabbitmq-giris.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
