# Ders 2.5.4 — Multipart form ve dosya binding

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.5.3

---

## 1. Bu Nedir?

`multipart/form-data` ile metin alanları ve dosyalar struct'a bind edilir. Dosya alanları `*multipart.FileHeader` veya Fiber file API ile okunur.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Upload endpoint'leri en sık multipart kullanır.
Boyut limiti ve dosya tipi doğrulaması binding sonrası yapılmalıdır.

---

## 3. Nasıl Yapılır?

```go
type UploadForm struct {
    Title string                `form:"title"`
    File  *multipart.FileHeader `form:"file"`
}

app.Post("/upload", func(c fiber.Ctx) error {
    var in UploadForm
    if err := c.Bind().Form(&in); err != nil {
        return err
    }
    if in.File == nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    return c.JSON(fiber.Map{"title": in.Title, "filename": in.File.Filename})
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
mkdir alistirmalar/ders-2-5-4 -Force
cd alistirmalar/ders-2-5-4
go mod init ders-2-5-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Multipart form ve dosya binding** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Dosya boyut limiti koymamak | App Config BodyLimit ve form limit ayarla |
| Filename'e güvenmek | UUID ile yeniden adlandır, path traversal önle |

---

## 6. Mini Quiz

**S1:** Multipart bind metodu?

**S2:** Dosya alan tipi?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.Bind().Form(&struct)`
**C2:** `*multipart.FileHeader`

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

PDF/JPEG whitelist + max 5MB upload endpoint'i yaz.

---

## Sonraki Ders

→ [Ders 2.5.5 — Bind.All()](05-05-bind-all-tum-kaynaklardan-tek-seferde.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
