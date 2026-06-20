# Ders 2.5.1 — c.Bind() — JSON, XML, CBOR, MsgPack, form, query, header, cookie, URI

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.4.27

---

## 1. Bu Nedir?

Fiber v3 `c.Bind()` ile istek gövdesini ve metadata'yı struct'a map eder. Content-Type'a göre JSON, XML, CBOR, MsgPack; ayrıca form, query, header (`reqHeader`), cookie ve URI kaynakları desteklenir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Manuel parse kod tekrarı ve tip hatası üretir.
Tek struct ile çok kaynaklı istek modeli REST handler'larını sadeleştirir.

---

## 3. Nasıl Yapılır?

```go
type CreateOrder struct {
    ProductID int    `json:"product_id" form:"product_id"`
    Qty       int    `json:"qty" form:"qty"`
    Source    string `reqHeader:"X-Source"`
    Session   string `cookie:"session"`
}

app.Post("/orders", func(c fiber.Ctx) error {
    var in CreateOrder
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.JSON(fiber.Map{"ok": true, "order": in})
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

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
mkdir alistirmalar/ders-2-5-1 -Force
cd alistirmalar/ders-2-5-1
go mod init ders-2-5-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **JSON, XML, CBOR, MsgPack, form, query, header, cookie, URI** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Content-Type uyumsuz body bind | Doğru Bind alt metodunu seç (`Body`, `Form`) |
| Header için `header` tag kullanmak | v3'te `reqHeader` tag kullan |

---

## 6. Mini Quiz

**S1:** JSON body bind?

**S2:** Header alanı struct tag?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.Bind().Body(&struct)`
**C2:** `reqHeader:"X-Name"`

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

JSON + reqHeader + cookie içeren CreateUser endpoint'i yaz; curl örnekleri ekle.

---

## Sonraki Ders

→ [Ders 2.5.2 — Struct tag'leri](05-02-struct-tag-leri-json-form-query-params-reqheader-cookie.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
