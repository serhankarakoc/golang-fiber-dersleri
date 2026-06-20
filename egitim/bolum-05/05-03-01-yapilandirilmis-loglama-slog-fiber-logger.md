# Ders 5.3.1 — Yapılandırılmış loglama — `slog` + Fiber logger

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Modül 5.2; 1.7.11

---

## 1. Bu Nedir?

**slog** (Go 1.21+), yapılandırılmış loglama standardıdır — key-value alanları JSON veya text olarak çıkar. Fiber `middleware/logger` veya custom middleware ile `slog` entegre edilir.

Düz `log.Println` yerine makine tarafından parse edilebilir log üretirsin.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Prod gözlemlenebilirlik:

- ELK/Loki/Grafana'da filtreleme (`level=error`, `user_id=42`)
- Log aggregation ve alert
- Fiber istek metadata'sı (method, path, status, latency) tek satırda

---

## 3. Nasıl Yapılır?

### slog + Fiber middleware

```go
package main

import (
    "log/slog"
    "os"
    "time"

    "github.com/gofiber/fiber/v3"
)

func SlogMiddleware(log *slog.Logger) fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        log.Info("request",
            slog.String("method", c.Method()),
            slog.String("path", c.Path()),
            slog.Int("status", c.Response().StatusCode()),
            slog.Duration("latency", time.Since(start)),
            slog.String("ip", c.IP()),
        )
        return err
    }
}

func main() {
    log := slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
        Level: slog.LevelInfo,
    }))

    app := fiber.New()
    app.Use(SlogMiddleware(log))
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Info("server starting", slog.String("addr", ":3000"))
    _ = app.Listen(":3000")
}
```

### Fiber built-in logger (3.2.1)

```go
import "github.com/gofiber/fiber/v3/middleware/logger"

app.Use(logger.New(logger.Config{
    Format: "${time} ${status} ${latency} ${method} ${path}\n",
}))
```

| Yaklaşım | Ne zaman |
|----------|----------|
| slog custom | Tam JSON kontrolü |
| Fiber logger | Hızlı başlangıç |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-1 -Force
cd alistirmalar/ders-5-3-1
go mod init ders-5-3-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`slog` + Fiber logger** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| PII loglama | Email/TC maskele veya çıkar |
| Senkron disk I/O her istekte | Async handler veya sampling |
| Log format tutarsız | Tek schema — JSON standard |
| slog + fmt.Println karışık | Tek logger instance |

---

## 6. Mini Quiz

**S1:** slog avantajı?

**S2:** JSONHandler ne üretir?

**S3:** Latency nasıl loglanır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Yapılandırılmış key-value log
**C2:** Satır başına JSON obje
**C3:** time.Since(start) + slog.Duration

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

slog JSON middleware + error alanları; örnek log satırını README'ye yapıştır.

---

## Sonraki Ders

→ [Ders 5.3.2 — Log seviyeleri ve correlation ID](05-03-02-log-seviyeleri-ve-correlation-id.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
