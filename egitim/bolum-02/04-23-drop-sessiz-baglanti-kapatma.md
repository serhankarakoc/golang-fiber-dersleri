# Ders 2.4.23 — Drop() — sessiz bağlantı kapatma

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.4.22

---

## 1. Bu Nedir?

`Drop()` istemci bağlantısını yanıt göndermeden sessizce kapatır. Slowloris, bot filtreleme veya erken abort senaryolarında kullanılır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Kaynak tüketen kötü niyetli bağlantılara minimal maliyetle son verilir.
Normal 4xx/5xx yerine sessiz drop bazen tercih edilir.

---

## 3. Nasıl Yapılır?

```go
app.Use(func(c fiber.Ctx) error {
    if c.Get("User-Agent") == "" {
        _ = c.Drop()
        return nil
    }
    return c.Next()
})

app.Get("/expensive", func(c fiber.Ctx) error {
    if !isAllowed(c.IP()) {
        return c.Drop()
    }
    return c.SendString("ok")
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
mkdir alistirmalar/ders-2-4-23 -Force
cd alistirmalar/ders-2-4-23
go mod init ders-2-4-23
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **sessiz bağlantı kapatma** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Her hatada Drop kullanmak | API client'lar için anlamlı HTTP status tercih et |
| Drop sonrası hâlâ response yazmaya çalışmak | Drop'tan sonra handler'dan çık |

---

## 6. Mini Quiz

**S1:** Drop ne yapar?

**S2:** Ne zaman tercih edilir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bağlantıyı yanıt göndermeden kapatır
**C2:** Bot/abuse filtreleme, erken abort

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Rate limit aşımında Drop vs 429 karşılaştırması yap; hangi senaryoda hangisi uygun not al.

---

## Sonraki Ders

→ [Ders 2.4.24 — End()](04-24-end-yaniti-sonlandir.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
