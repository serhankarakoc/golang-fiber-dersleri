# Ders 2.3.15 — 404 ve 405 handler — özel hata sayfaları

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.14

---

## 1. Bu Nedir?

404 (bulunamadı) ve 405 (metod uygun değil) yanıtlarını özelleştirerek API deneyimini iyileştirebilirsin.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Varsayılan hatalar müşteri uygulamalarında zayıf teşhis üretir.
Tutarlı hata şeması hata yönetimini kolaylaştırır.

---

## 3. Nasıl Yapılır?

```go
app.Use(func(c fiber.Ctx) error {
    return c.Status(404).JSON(fiber.Map{
        "error": "route_bulunamadi",
        "path":  c.Path(),
    })
})

app.Get("/only-get", func(c fiber.Ctx) error { return c.SendString("ok") })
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
mkdir alistirmalar/ders-2-3-15 -Force
cd alistirmalar/ders-2-3-15
go mod init ders-2-3-15
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **özel hata sayfaları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Tüm hataları 404 döndürmek | 405 ve diğerlerini doğru ayır |
| Hata yanıt formatını endpoint'ten endpoint'e değiştirmek | Tek bir hata sözleşmesi kullan |

---

## 6. Mini Quiz

**S1:** 404 ile 405 farkı nedir?

**S2:** Özel hata gövdesi neden iyi?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Biri route yok, diğeri metod desteklenmiyor
**C2:** Client tarafı hata işleme daha tutarlı olur

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Kurumsal hata JSON şemasını çıkar; 404/405 için örnek response ekle.

---

## Sonraki Ders

→ [Ders 2.3.16 — 501](03-16-desteklenmeyen-http-metodu-501.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
