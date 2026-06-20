# Ders 3.2.7 — Compress

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.2 | **Ön koşul:** Ders 3.2.6

---

## 1. Bu Nedir?

**Compress**, yanıt gövdesini gzip/deflate/brotli ile sıkıştırır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

JSON/HTML boyutu küçülür; bant genişliği ve TTFB iyileşir.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/compress
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/compress"
)

func main() {
    app := fiber.New()
    app.Use(compress.New(compress.Config{
    Level: compress.LevelBestSpeed,
})))
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `Next` | Atla | `nil` |
| `Level` | Sıkıştırma seviyesi | LevelDefault |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-2-7 -Force
cd alistirmalar/ders-3-2-7
go mod init ders-3-2-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Compress** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Zaten sıkışık dosyada compress | Static için MaxAge + compress dikkat |

---

## 6. Mini Quiz

**S1:** Hangi header?

**S2:** Bu konuyu üretimde ilk nerede kullanırsın?

**S3:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S4:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Content-Encoding

**C2:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C3:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C4:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Compress middleware'ini projene ekle; config tablosundan 2 alanı değiştirip davranış farkını yaz.

---

## Sonraki Ders

→ [Ders 3.2.8](02-08-etag.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
