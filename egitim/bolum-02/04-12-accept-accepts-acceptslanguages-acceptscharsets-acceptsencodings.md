# Ders 2.4.12 — Accept, Accepts, AcceptsLanguages, AcceptsCharsets, AcceptsEncodings

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.11

---

## 1. Bu Nedir?

Content negotiation: istemcinin kabul ettiği format, dil, charset ve encoding Fiber'ın `Accept*` ailesiyle okunur.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Çok dilli API ve sıkıştırma middleware'i Accept bilgisine dayanır.
Yanlış negotiation gereksiz serialize maliyeti yaratır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/negotiate", func(c fiber.Ctx) error {
    switch c.Accepts("json", "xml", "html") {
    case "json":
        return c.JSON(fiber.Map{"lang": c.AcceptsLanguages("tr", "en")})
    case "xml":
        return c.XML(fiber.Map{"lang": "tr"})
    default:
        return c.Status(fiber.StatusNotAcceptable).SendString("desteklenmiyor")
    }
})

app.Get("/encoding", func(c fiber.Ctx) error {
    enc := c.AcceptsEncodings("gzip", "deflate", "br")
    return c.JSON(fiber.Map{"encoding": enc})
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-4-12 -Force
cd alistirmalar/ders-2-4-12
go mod init ders-2-4-12
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Accept, Accepts, AcceptsLanguages, AcceptsCharsets, AcceptsEncodings** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Accepts dönüşünü kontrol etmemek | Boş string = eşleşme yok, fallback planla |
| Charset varsayımı yapmak | `AcceptsCharsets` ile UTF-8 desteğini doğrula |

---

## 6. Mini Quiz

**S1:** Format seçimi hangi metod?

**S2:** 406 ne zaman?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Accepts("json", "xml")`
**C2:** Hiçbir Accept türü eşleşmediğinde

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

TR/EN mesaj dönen endpoint yaz; Accept-Language'a göre metin seç.

---

## Sonraki Ders

→ [Ders 2.4.13 — Attachment ve Download](04-13-attachment-download-dosya-indirme.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
