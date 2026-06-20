# Ders 2.5.3 — Embedded struct binding

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.5.2

---

## 1. Bu Nedir?

Gömülü (embedded) struct alanları binding'de düzleştirilir; pagination, audit gibi ortak parçalar tekrar kullanılır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

DRY prensibi DTO tasarımında da geçerlidir.
Embed ile tag'ler alt struct'ta kalır, üst struct temiz kalır.

---

## 3. Nasıl Yapılır?

```go
type Pagination struct {
    Page  int `query:"page"`
    Limit int `query:"limit"`
}

type ListUsersReq struct {
    Pagination
    Role string `query:"role"`
}

app.Get("/users", func(c fiber.Ctx) error {
    var req ListUsersReq
    if err := c.Bind().Query(&req); err != nil {
        return err
    }
    return c.JSON(req)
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
mkdir alistirmalar/ders-2-5-3 -Force
cd alistirmalar/ders-2-5-3
go mod init ders-2-5-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Embedded struct binding** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Embed struct'ta tag unutmak | Her bindable alana doğru tag ekle |
| Aynı tag adını embed ve parent'ta çakıştırmak | Tag çakışmasından kaçın |

---

## 6. Mini Quiz

**S1:** Embed binding avantajı?

**S2:** Pagination embed hangi tag?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Ortak alanları yeniden kullanma
**C2:** `query` tag'leri alt struct'ta

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Audit (reqHeader trace) + Pagination embed'li list endpoint tasarla.

---

## Sonraki Ders

→ [Ders 2.5.4 — Multipart ve dosya binding](05-04-multipart-form-ve-dosya-binding.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
