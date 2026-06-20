# Ders 5.3.2 — Log seviyeleri ve correlation ID

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.3.1; 3.2.3

---

## 1. Bu Nedir?

**Log seviyeleri** (Debug, Info, Warn, Error) gürültüyü filtreler. **Correlation ID** (request ID), dağıtık sistemde tek isteği uçtan uca izlemek için tüm servis loglarında aynı ID taşınır.

Fiber `middleware/requestid` correlation ID üretir veya gelen header'ı kullanır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Incident response:

- "Bu kullanıcının isteği hangi microservice'te fail etti?"
- Prod'da Debug kapalı — maliyet ve gürültü
- Support ticket → correlation ID ile log arama

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

app.Use(requestid.New(requestid.Config{
    Header: "X-Request-ID",
}))

app.Use(func(c fiber.Ctx) error {
    reqID := requestid.FromContext(c)
    slog.Info("incoming",
        slog.String("request_id", reqID),
        slog.String("path", c.Path()),
    )
    err := c.Next()
    if err != nil {
        slog.Error("handler error",
            slog.String("request_id", reqID),
            slog.Any("error", err),
        )
    }
    return err
})

// Downstream çağrıda header ilet
client.SetHeader("X-Request-ID", requestid.FromContext(c))
```

### Seviye yönetimi

```go
level := slog.LevelInfo
if os.Getenv("DEBUG") == "1" {
    level = slog.LevelDebug
}
handler := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: level})
```

| Seviye | Kullanım |
|--------|----------|
| Debug | Geliştirme detayı |
| Info | Normal akış |
| Warn | Anormal ama devam |
| Error | Hata, müdahale gerek |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-2 -Force
cd alistirmalar/ders-5-3-2
go mod init ders-5-3-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Log seviyeleri ve correlation ID** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Request ID her logda yok | Middleware'de context'e ekle |
| UUID üretip header set etmemek | Response'a da X-Request-ID dön |
| Prod'da Debug açık | Env ile kontrol |
| Downstream'e ID iletilmiyor | Outbound header zorunlu |

---

## 6. Mini Quiz

**S1:** Correlation ID amacı?

**S2:** requestid middleware ne?

**S3:** Error logda ne olmalı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek isteği tüm servislerde izlemek
**C2:** ID üretir veya header'dan alır
**C3:** request_id + error detayı

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

2 servisli mock: API → worker; X-Request-ID zincirini log örnekleriyle göster.

---

## Sonraki Ders

→ [Ders 5.3.3 — OpenTelemetry — trace, metric, log](05-03-03-opentelemetry-trace-metric-log.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
