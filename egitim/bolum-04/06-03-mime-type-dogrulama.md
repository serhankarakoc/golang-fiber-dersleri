# Ders 4.6.3 — MIME type doğrulama

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.6.2

---

## 1. Bu Nedir?

**MIME type**, dosya içeriğinin türünü belirtir. Sadece uzantıya güvenilmez — `malware.exe` → `malware.pdf` rename saldırısı.

TaskFlow: sadece `image/*`, `application/pdf` kabul.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Kötü amaçlı dosya upload güvenlik açığı. Magic byte sniffing gerçek türü tespit eder.

---

## 3. Nasıl Yapılır?

```go
import "github.com/gabriel-vasile/mimetype"

var allowedMimes = map[string]struct{}{
    "image/jpeg": {},
    "image/png":  {},
    "application/pdf": {},
}

func validateFile(r io.Reader, filename string) ([]byte, string, error) {
    buf, err := io.ReadAll(io.LimitReader(r, 512)) // sniff için ilk bytes
    if err != nil {
        return nil, "", err
    }
    mime := mimetype.Detect(buf)
    if _, ok := allowedMimes[mime.String()]; !ok {
        return nil, "", fmt.Errorf("desteklenmeyen dosya türü: %s", mime.String())
    }
    return buf, mime.String(), nil
}

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, _ := c.FormFile("file")
    f, _ := file.Open()
    defer f.Close()
    buf, mime, err := validateFile(f, file.Filename)
    if err != nil {
        return fiber.NewError(fiber.StatusUnsupportedMediaType, err.Error())
    }
    // buf + kalan stream ile kaydet
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-6-3 -Force
cd alistirmalar/ders-4-6-3
go mod init ders-4-6-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **MIME type doğrulama** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sadece Header Content-Type | Client yalan söyleyebilir |
| Sadece uzantı kontrolü | Magic byte sniff |
| Tüm image/* wildcard | Explicit whitelist |
| Sniff sonrası stream kaybı | buf'ı birleştir veya TeeReader |

---

## 6. Mini Quiz

**S1:** Magic byte ne?

**S2:** 415 status?

**S3:** mimetype.Detect ne yapar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Dosya başındaki imza (PDF: %PDF)
**C2:** Unsupported Media Type
**C3:** İçerikten MIME tahmin eder

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Allowed mime list config'ten gelsin. Unit test: fake pdf, real pdf, exe-rename.

---

## Sonraki Ders

→ [Ders 4.6.4 — Path traversal](06-04-guvenli-dosya-adi-path-traversal-korumasi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
