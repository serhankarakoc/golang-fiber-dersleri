# Ders 3.2.2 — Recover

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.2 | **Ön koşul:** Ders 3.2.1

---

## 1. Bu Nedir?

**Recover**, handler veya middleware'deki **panic**'i yakalar; sunucunun çökmesini engeller.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Beklenmeyen nil pointer veya index hatası tüm process'i düşürür. Recover 500 döndürür, process ayakta kalır.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/recover
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/recover"
)

func main() {
    app := fiber.New()
    package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/recover"
)

func main() {
    app := fiber.New()
    app.Use(recover.New(recover.Config{
        EnableStackTrace: true,
    }))
    app.Get("/panic", func(c fiber.Ctx) error {
        panic("bilerek")
    })
    log.Fatal(app.Listen(":3000"))
}
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `Next` | Middleware'i atla | `nil` |
| `EnableStackTrace` | Stack trace logla | false |
| `PanicHandler` | Panic sonrası yanıt | DefaultPanicHandler |
| `StackTraceHandler` | Stack trace yazıcı | defaultStackTraceHandler |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-2-2 -Force
cd alistirmalar/ders-3-2-2
go mod init ders-3-2-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Recover** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Recover olmadan prod | Her zaman en üstte recover |
| Panic'i normal akış sanmak | Hata için `return err` kullan |

---

## 6. Mini Quiz

**S1:** Recover ne yakalar?
**S2:** Stack trace ne zaman açılır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `Next()` çağrılmazsa ne olur?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** panic
**C2:** EnableStackTrace: true

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Handler zinciri kesilir; istek yanıtsız kalabilir.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Recover middleware'ini projene ekle; config tablosundan 2 alanı değiştirip davranış farkını yaz.

---

## Sonraki Ders

→ [Ders 3.2.3](02-03-requestid.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
