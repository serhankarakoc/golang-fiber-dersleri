# Ders 3.1.7 — v3'te middleware verisine erişim değişikliği

🟢 **Seviye** | **Süre:** ~30 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.6

---

## 1. Bu Nedir?

Fiber v3, middleware verisini taşımak için **`fiber.StoreInContext` / `fiber.ValueFromContext`** generic API'sini önerir. `c.Locals` hâlâ çalışır; v3'te tip güvenli context anahtarları tercih edilir.

| v2 alışkanlık | v3 öneri |
|---------------|----------|
| `c.Locals("key")` | Typed context key + `ValueFromContext[T]` |
| `*fiber.Ctx` | `fiber.Ctx` interface |
| Handler'da `return` yok | `return c.JSON(...)` — `error` zorunlu |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Generic context API derleme zamanında tip hatası yakalar. Logger middleware `${locals:...}` tag'leri ve `log.WithContext` ile aynı veriye erişir — tutarlı observability sağlar.

---

## 3. Nasıl Yapılır?

```go
type userIDKey struct{}

func AuthV3() fiber.Handler {
    return func(c fiber.Ctx) error {
        fiber.StoreInContext(c, userIDKey{}, int64(99))
        return c.Next()
    }
}

app.Use(AuthV3())
app.Get("/profile", func(c fiber.Ctx) error {
    id, err := fiber.ValueFromContext[int64](c, userIDKey{})
    if err != nil {
        return fiber.NewError(fiber.StatusUnauthorized, "giriş gerekli")
    }
    return c.JSON(fiber.Map{"id": id})
})
```

Logger tag örneği: `Format: "${locals:userID} ${method} ${path}\n"` (middleware önce `c.Locals("userID", id)` set etmeli).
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
mkdir alistirmalar/ders-3-1-7 -Force
cd alistirmalar/ders-3-1-7
go mod init ders-3-1-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **v3'te middleware verisine erişim değişikliği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| v2 pointer handler kullanmak | `func(c fiber.Ctx) error` imzasına geç |
| Context key olarak string | Boş struct key kullan — çakışma olmaz |
| Middleware verisini loglamadan auth | RequestID ve user context'i logger'dan önce hazırla |

---

## 6. Mini Quiz

**S1:** `StoreInContext` avantajı?
**S2:** v3 handler neden `error` döner?
**S3:** Logger `${locals:x}` ne zaman çalışır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tip güvenli, private key ile veri taşıma
**C2:** Merkezi hata yönetimi için
**C3:** Middleware önce `c.Locals("x", ...)` set ettiğinde

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Typed key ile tenant middleware yaz; handler ve logger formatında tenant ID görünsün.

---

## Sonraki Ders

→ [Ders 3.2.1](02-01-logger.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
