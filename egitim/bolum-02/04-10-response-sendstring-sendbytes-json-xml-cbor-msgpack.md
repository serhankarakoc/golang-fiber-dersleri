# Ders 2.4.10 — Response: SendString, SendBytes, JSON, XML, CBOR, MsgPack

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.9

---

## 1. Bu Nedir?

Fiber v3 çoklu serialization formatını destekler: düz metin, JSON, XML, CBOR ve MsgPack.

| Metod | Content-Type |
|---|---|
| `SendString` / `SendBytes` | text/plain veya custom |
| `JSON` | application/json |
| `XML` | application/xml |
| `CBOR` / `MsgPack` | binary formatlar |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Mobil/IoT istemcilerde bant genişliği için CBOR/MsgPack tercih edilebilir.
Doğru format seçimi latency ve payload boyutunu doğrudan etkiler.

---

## 3. Nasıl Yapılır?

```go
type Product struct {
    ID   int    `json:"id" cbor:"id" msgpack:"id"`
    Name string `json:"name" cbor:"name" msgpack:"name"`
}

app.Get("/products/1/json", func(c fiber.Ctx) error {
    return c.JSON(Product{ID: 1, Name: "Kalem"})
})

app.Get("/products/1/cbor", func(c fiber.Ctx) error {
    return c.CBOR(Product{ID: 1, Name: "Kalem"})
})

app.Get("/products/1/msgpack", func(c fiber.Ctx) error {
    return c.MsgPack(Product{ID: 1, Name: "Kalem"})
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
mkdir alistirmalar/ders-2-4-10 -Force
cd alistirmalar/ders-2-4-10
go mod init ders-2-4-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Response: SendString, SendBytes, JSON, XML, CBOR, MsgPack** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| XML struct tag unutmak | XML için `xml:"field"` tag ekle |
| Binary formatı tarayıcıda JSON sanmak | Accept/Content-Type ile format seç |

---

## 6. Mini Quiz

**S1:** CBOR ne zaman mantıklı?

**S2:** `SendBytes` ne için?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Küçük binary payload, düşük overhead gerektiğinde
**C2:** Ham byte yanıt (dosya parçası, protobuf vb.)

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Tek handler'da `Accept` header'a göre JSON veya MsgPack dön (content negotiation).

---

## Sonraki Ders

→ [Ders 2.4.11 — Status, Format, Type](04-11-status-format-type-set-append.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
