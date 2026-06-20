# Ders 2.4.27 — Fresh, Stale, ETag — önbellek kontrolü

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.4.26

---

## 1. Bu Nedir?

HTTP conditional request: `Fresh()`/`Stale()` cache durumu, `ETag()` entity tag üretir. `If-None-Match` ile 304 Not Modified dönebilirsin.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Statik ve yarı-statik içerikte bant genişliği tasarrufu sağlar.
CDN/browser cache ile uyumlu API tasarımı için şarttır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/asset", func(c fiber.Ctx) error {
    body := []byte("sabit-icerik-v1")
    etag := c.ETag(body)

    if c.Fresh() {
        return c.SendStatus(fiber.StatusNotModified)
    }

    c.Set("ETag", etag)
    c.Set("Cache-Control", "public, max-age=60")
    return c.Send(body)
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
mkdir alistirmalar/ders-2-4-27 -Force
cd alistirmalar/ders-2-4-27
go mod init ders-2-4-27
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **önbellek kontrolü** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ETag üretmeden Fresh kontrolü | Önce ETag/Last-Modified set et |
| Dinamik kişisel veride agresif public cache | Cache-Control: private veya no-store |

---

## 6. Mini Quiz

**S1:** 304 ne zaman?

**S2:** Stale ne anlama gelir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İçerik değişmemişse If-None-Match eşleşince
**C2:** Önbellek doğrulama gerektirir

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Versioned static asset endpoint'i yaz; ETag değişimini content güncellemesiyle test et.

---

## Sonraki Ders

→ [Ders 2.5.1 — c.Bind()](05-01-c-bind-json-xml-cbor-msgpack-form-query-header-cookie-uri.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
