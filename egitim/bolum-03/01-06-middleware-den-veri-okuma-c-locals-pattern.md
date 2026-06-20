# Ders 3.1.6 — Middleware'den veri okuma — `c.Locals()` pattern

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.5

---

## 1. Bu Nedir?

**`c.Locals(key, value)`**, istek kapsamında geçici veri taşır — auth middleware kullanıcı ID'sini yazar, handler okur.

Analoji: Yolcu bilekliği (request scope); uçuş bitince silinir.

---

## 2. Neden Lazım?

Handler imzasını şişirmeden middleware → handler veri aktarımı sağlar. Global değişken kullanmak eşzamanlı isteklerde **race condition** üretir.

---

## 3. Nasıl Yapılır?

```go
func Auth() fiber.Handler {
    return func(c fiber.Ctx) error {
        token := c.Get("Authorization")
        if token == "" {
            return fiber.NewError(fiber.StatusUnauthorized, "token yok")
        }
        c.Locals("userID", int64(42))
        return c.Next()
    }
}

app.Use(Auth())
app.Get("/me", func(c fiber.Ctx) error {
    uid, ok := c.Locals("userID").(int64)
    if !ok {
        return fiber.NewError(fiber.StatusInternalServerError, "userID yok")
    }
    return c.JSON(fiber.Map{"user_id": uid})
})
```

**Tip güvenliği:** Type assertion (`.(int64)`) veya v3 `fiber.ValueFromContext` kullan.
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
mkdir alistirmalar/ders-3-1-6 -Force
cd alistirmalar/ders-3-1-6
go mod init ders-3-1-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`c.Locals()` pattern** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Global map'te user saklamak | `c.Locals` kullan — istek bazlı |
| Key isimlerini dağınık tutmak | Sabitler: const UserIDKey = "userID" |
| Type assertion kontrolsüz | `ok` ile kontrol et |

---

## 6. Mini Quiz

**S1:** `c.Locals` ne kadar yaşar?
**S2:** Neden global değişken kötü?
**S3:** Auth middleware ne yazar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek HTTP isteği boyunca
**C2:** Eşzamanlı istekler birbirinin verisini ezer
**C3:** Genelde user ID, rol, tenant

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Auth middleware `role` locals'a yazsın; handler sadece `admin` rolüne 200 dönsün.

---

## Sonraki Ders

→ [Ders 3.1.7](01-07-v3-te-middleware-verisine-erisim-degisikligi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
