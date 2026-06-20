# Ders 2.4.24 — End() — yanıtı sonlandır

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.4.23

---

## 1. Bu Nedir?

`End()` yanıt gövdesini keser ve bağlantıyı sonlandırır; streaming veya kısmi yanıt senaryolarında kontrollü bitiş sağlar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Middleware zincirinde erken çıkış veya stream abort için net API gerekir.
Yanlış kullanım eksik/bozuk yanıt üretebilir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/partial", func(c fiber.Ctx) error {
    _, _ = c.WriteString("baslangic...")
    if shouldAbort(c) {
        return c.End()
    }
    _, _ = c.WriteString("devam")
    return nil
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
mkdir alistirmalar/ders-2-4-24 -Force
cd alistirmalar/ders-2-4-24
go mod init ders-2-4-24
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **yanıtı sonlandır** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| End sonrası Next çağırmak | End'den sonra zinciri devam ettirme |
| End ile Drop'u karıştırmak | End yanıt başlamışsa; Drop sessiz kapatma |

---

## 6. Mini Quiz

**S1:** End ne zaman?

**S2:** Drop farkı?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Yanıt yazımını erken kesmek gerektiğinde
**C2:** Drop genelde yanıtsız kapatma

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Streaming endpoint'te client disconnect simüle et; End veya context cancel ile temiz kapanış sağla.

---

## Sonraki Ders

→ [Ders 2.4.25 — NewWithCustomCtx](04-25-newwithcustomctx-ozel-context-sinifi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
