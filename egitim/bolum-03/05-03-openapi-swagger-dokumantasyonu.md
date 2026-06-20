# Ders 3.5.3 — OpenAPI/Swagger dokümantasyonu

🔴 **Seviye** | **Süre:** ~35 dk | **Modül:** Modül 3.5 | **Ön koşul:** Ders 3.5.2

---

## 1. Bu Nedir?

**OpenAPI/Swagger dokümantasyonu**: Swagger UI + OpenAPI spec sunar. Contrib paketi — Fiber core dışı ekosistem.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Observability, gerçek zamanlı iletişim ve gelişmiş sıkıştırma prod ihtiyaçlarıdır; contrib resmi topluluk paketleridir.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/contrib/v3/swagger
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/contrib/v3/swagger"
)

func main() {
    app := fiber.New()
    app.Use(swagger.New(swagger.Config{FilePath: "./docs/swagger.json"}))
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `FilePath` | OpenAPI JSON/YAML | — |
| `Path` | UI path | /swagger |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-5-3 -Force
cd alistirmalar/ders-3-5-3
go mod init ders-3-5-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **OpenAPI/Swagger dokümantasyonu** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Contrib sürüm uyumsuzluğu | Fiber v3 ile eşleşen contrib tag |
| Prod secret hardcode | Env kullan |
| WebSocket'te origin * | Origins kısıtla |

---

## 6. Mini Quiz

**S1:** Contrib vs core?
**S2:** otelfiber ne?
**S3:** brotli vs compress?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Core fiber repo; contrib ayrı modül
**C2:** OpenTelemetry trace middleware
**C3:** Brotli daha iyi oran, daha yavaş

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

OpenAPI/Swagger dokümantasyonu PoC yaz; `notlarim/3-5-3.md` özetle.

---

## Sonraki Ders

→ [Ders 3.5.4](05-04-websocket-gercek-zamanli-iletisim.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
