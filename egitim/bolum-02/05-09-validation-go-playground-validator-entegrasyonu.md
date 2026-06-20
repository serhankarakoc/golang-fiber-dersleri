# Ders 2.5.9 — Validation: go-playground/validator entegrasyonu

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.5.8

---

## 1. Bu Nedir?

Bind sonrası `go-playground/validator` ile struct tag validation (`validate:"required,email"`) uygulanır. Fiber v3 validator'ı Config veya middleware ile bağlar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Syntax doğru olsa bile iş kuralları (email format, min length) validation gerektirir.
Merkezi validation tutarlı 400 yanıtları üretir.

---

## 3. Nasıl Yapılır?

```go
import "github.com/go-playground/validator/v10"

type RegisterReq struct {
    Email    string `json:"email" validate:"required,email"`
    Password string `json:"password" validate:"required,min=8"`
}

var validate = validator.New()

app.Post("/register", func(c fiber.Ctx) error {
    var in RegisterReq
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    if err := validate.Struct(in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.SendStatus(201)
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
mkdir alistirmalar/ders-2-5-9 -Force
cd alistirmalar/ders-2-5-9
go mod init ders-2-5-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Validation: go-playground/validator entegrasyonu** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Validation'ı bind ile karıştırmak | Önce bind, sonra validate sırası |
| Hata mesajını ham validator string olarak dönmek | Kullanıcı dostu map'e çevir |

---

## 6. Mini Quiz

**S1:** Email validation tag?

**S2:** Bind vs validate sırası?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `validate:"required,email"`
**C2:** Önce bind, sonra validate

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Validation hatalarını alan bazlı JSON map'e dönüştüren helper yaz.

---

## Sonraki Ders

→ [Ders 2.5.10 — sync.Pool binding](05-10-sync-pool-ile-binding-performansi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
