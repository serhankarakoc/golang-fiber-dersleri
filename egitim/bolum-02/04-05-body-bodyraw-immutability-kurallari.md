# Ders 2.4.5 — Body, BodyRaw — immutability kuralları

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.4

---

## 1. Bu Nedir?

`Body()` ve `BodyRaw()` istek gövdesini döndürür. `Immutable: true` iken Fiber buffer'ı kopyalar; aksi halde referans geçici olabilir.

**Kural:** Handler dışına taşınacak body mutlaka kopyalanmalı veya `Immutable` açık olmalı.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

fasthttp buffer'ları istek sonrası yeniden kullanılır; kopyalamadan saklanan body bozulabilir.
Bu tür bug'lar üretimde nadiren ama çok zor yakalanır.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo", func(c fiber.Ctx) error {
    raw := c.BodyRaw() // []byte, Immutable açıkken güvenli kopya
    text := string(c.Body())
    return c.JSON(fiber.Map{"len": len(raw), "body": text})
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
mkdir alistirmalar/ders-2-4-5 -Force
cd alistirmalar/ders-2-4-5
go mod init ders-2-4-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **immutability kuralları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Body slice'ını global değişkende saklamak | `Immutable` veya explicit `append([]byte(nil), body...)` |
| JSON parse etmeden string'e çevirmek | Struct binding için `c.Bind()` tercih et |

---

## 6. Mini Quiz

**S1:** Immutable kapalıyken body neden risklidir?

**S2:** `BodyRaw()` ne döndürür?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Buffer istek sonrası yeniden kullanılabilir
**C2:** Ham body byte slice'ı

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Aynı POST endpoint'ini immutable açık/kapalı benchmark et; doğruluk ve hız notu çıkar.

---

## Sonraki Ders

→ [Ders 2.4.6 — Cookie yönetimi](04-06-cookies-cookie-clearcookie-expirecookie.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
