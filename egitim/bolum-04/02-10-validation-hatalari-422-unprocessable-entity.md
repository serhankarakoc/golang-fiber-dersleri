# Ders 4.2.10 — Validation hataları → 422 Unprocessable Entity

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.2.9

---

## 1. Bu Nedir?

**422 Unprocessable Entity**, istek JSON olarak geçerli ama **iş kuralları/doğrulama** başarısız olduğunda kullanılır.

400 = bozuk JSON/syntax; 422 = anlaşıldı ama reddedildi (boş title, geçersiz email).
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

400 ile validation karışırsa istemci JSON parser mı field mı hatalı ayırt edemez. 422 ile form alanı hataları gösterilebilir.

---

## 3. Nasıl Yapılır?

```go
type CreateTaskRequest struct {
    Title    string `json:"title" validate:"required,min=1,max=200"`
    DueDate  string `json:"due_date" validate:"omitempty,datetime=2006-01-02"`
}

func (h *TaskHandler) Create(c fiber.Ctx) error {
    var req CreateTaskRequest
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    if errs := validate.Struct(req); len(errs) > 0 {
        return c.Status(fiber.StatusUnprocessableEntity).JSON(response.Envelope{
            Success: false,
            Error:   &response.ErrorBody{Code: "VALIDATION", Message: "doğrulama hatası"},
            Data:    errs, // field → message map
        })
    }
    // ...
}
```

go-playground/validator ile struct tag doğrulama yaygındır.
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
mkdir alistirmalar/ders-4-2-10 -Force
cd alistirmalar/ders-4-2-10
go mod init ders-4-2-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Validation hataları → 422 Unprocessable Entity** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Validation için 400 kullanmak | 422 tercih et |
| Tek generic mesaj | Alan bazlı hata listesi dön |
| Service'te Fiber status | Service ValidationError dönsün; handler map etsin |
| Client-side validation'a güvenmek | Sunucu tarafı zorunlu |

---

## 6. Mini Quiz

**S1:** 400 vs 422?

**S2:** validate tag ne yapar?

**S3:** Data alanında ne döner?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** 400 format; 422 semantik/doğrulama
**C2:** Struct alanı kurallarını tanımlar
**C3:** Field hata listesi

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

User register için email format, password min 8 karakter validation; 422 yanıtında fields array döndür.

---

## Sonraki Ders

→ [Ders 4.2.11 — Redirect API](02-11-redirect-api-ve-flash-mesajlar.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
