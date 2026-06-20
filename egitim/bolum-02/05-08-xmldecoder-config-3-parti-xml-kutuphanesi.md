# Ders 2.5.8 — XMLDecoder config — 3. parti XML kütüphanesi

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.5.7

---

## 1. Bu Nedir?

`fiber.Config.XMLDecoder` ile varsayılan XML parse yerine 3. parti decoder (ör. daha toleranslı veya hızlı kütüphane) tanımlanır.

---

## 2. Neden Lazım?

Legacy XML servislerinde stdlib davranışı yetersiz kalabilir.
Merkezi decoder config tüm bind noktalarını etkiler.

---

## 3. Nasıl Yapılır?

```go
import "encoding/xml"

app := fiber.New(fiber.Config{
    XMLDecoder: xml.Unmarshal, // veya custom decoder func
})

type Note struct {
    Title string `xml:"title"`
}

app.Post("/xml", func(c fiber.Ctx) error {
    var n Note
    if err := c.Bind().Body(&n); err != nil {
        return err
    }
    return c.JSON(n)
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
mkdir alistirmalar/ders-2-5-8 -Force
cd alistirmalar/ders-2-5-8
go mod init ders-2-5-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **3. parti XML kütüphanesi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| XML tag namespace unutmak | Struct xml tag'lerini şema ile eşle |
| Decoder'ı nil bırakıp custom XML beklemek | Config'de XMLDecoder set et |

---

## 6. Mini Quiz

**S1:** XMLDecoder nerede?

**S2:** Bind hangi decoder'ı kullanır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `fiber.Config.XMLDecoder`
**C2:** App config'teki XMLDecoder

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Legacy XML örneğini bind et; namespace ve attribute mapping'i dokümante et.

---

## Sonraki Ders

→ [Ders 2.5.9 — Validation](05-09-validation-go-playground-validator-entegrasyonu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
