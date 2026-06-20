# Ders 2.4.22 — Değer gizleme (redact) — hassas veri maskeleme

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.4.21

---

## 1. Bu Nedir?

Fiber v3 varsayılan olarak log ve hata mesajlarında hassas değerleri (token, key, origin) **redact** eder. Middleware ve client config'inde `DisableValueRedaction: true` ile ham değer gösterilebilir — yalnızca debug için.

Etkilenen alanlar: Cache, CORS, CSRF, Idempotency, Limiter, HTTP client vb.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Production log'larında API key sızıntısı ciddi güvenlik olayıdır.
Redaction varsayılan güvenli; troubleshooting'de kontrollü opt-out gerekir.

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/limiter"
)

// Guvenli varsayilan — redaction acik
app.Use(limiter.New())

// YALNIZCA yerel debug icin
app.Use(limiter.New(limiter.Config{
    DisableValueRedaction: true,
}))

// HTTP client
cc := client.New(client.Config{
    DisableValueRedaction: true, // debug — prod'da false birak
})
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
mkdir alistirmalar/ders-2-4-22 -Force
cd alistirmalar/ders-2-4-22
go mod init ders-2-4-22
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **hassas veri maskeleme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Prod'da DisableValueRedaction açık bırakmak | Yalnızca geçici debug'ta aç, commit etme |
| Redact'in güvenlik yerine geçtiğini sanmak | Hassas veriyi log'a hiç yazmamaya çalış |

---

## 6. Mini Quiz

**S1:** DisableValueRedaction default değeri?

**S2:** Redact ne zaman kapatılır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** false — redaction açık
**C2:** Yalnızca kontrollü troubleshooting sırasında

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Limiter + CSRF middleware'lerinde redact davranışını test eden mini integration test yaz.

---

## Sonraki Ders

→ [Ders 2.4.23 — Drop()](04-23-drop-sessiz-baglanti-kapatma.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
