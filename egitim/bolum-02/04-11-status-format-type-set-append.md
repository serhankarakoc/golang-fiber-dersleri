# Ders 2.4.11 — Status, Format, Type, Set, Append

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.10

---

## 1. Bu Nedir?

Yanıt metadata'sı `Status`, `Type`, `Set`, `Append` ile yönetilir. `Format` Accept header'a göre otomatik format seçebilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Doğru status code REST sözleşmesinin parçasıdır.
Header manipülasyonu cache, CORS ve güvenlik politikalarına bağlanır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/created", func(c fiber.Ctx) error {
    c.Status(fiber.StatusCreated)
    c.Set("Location", "/resources/99")
    c.Append("Vary", "Accept")
    c.Type("json")
    return c.JSON(fiber.Map{"id": 99})
})

app.Get("/multi-vary", func(c fiber.Ctx) error {
    c.Append("Vary", "Accept-Encoding")
    c.Append("Vary", "Accept-Language")
    return c.SendString("ok")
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
mkdir alistirmalar/ders-2-4-11 -Force
cd alistirmalar/ders-2-4-11
go mod init ders-2-4-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Status, Format, Type, Set, Append** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Status set etmeden hata body göndermek | Önce `c.Status(4xx/5xx)` sonra body |
| `Set` yerine duplicate header için Append unutmak | Çoklu Vary için `Append` kullan |

---

## 6. Mini Quiz

**S1:** 201 Created ile hangi header yaygın?

**S2:** `Append` ne zaman?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Location`
**C2:** Aynı header'a birden fazla değer eklerken

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

REST CRUD için status code tablosu (200/201/204/400/404) ve her biri için mini handler yaz.

---

## Sonraki Ders

→ [Ders 2.4.12 — Accept negotiation](04-12-accept-accepts-acceptslanguages-acceptscharsets-acceptsencodings.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
