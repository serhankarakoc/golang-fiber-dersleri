# Ders 2.3.4 — Route parametreleri: :id, wildcard *, plus +

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.3

---

## 1. Bu Nedir?

Fiber route'larda isimli parametre (`:id`), wildcard (`*`) ve plus (`+`) desenleri destekler.
Dinamik path eşleme bu dersin çekirdeğidir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Doğru pattern kullanımı hem güvenlik hem okunabilirlik sağlar.
Gereğinden geniş wildcard'lar hatalı eşleşme üretebilir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/users/:id", func(c fiber.Ctx) error {
    return c.SendString("id=" + c.Params("id"))
})

app.Get("/files/*", func(c fiber.Ctx) error {
    return c.SendString("wildcard yakalandi")
})

app.Get("/docs/+", func(c fiber.Ctx) error {
    return c.SendString("plus route")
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
mkdir alistirmalar/ders-2-3-4 -Force
cd alistirmalar/ders-2-3-4
go mod init ders-2-3-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Route parametreleri: :id, wildcard *, plus +** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Geniş wildcard ile hassas path'leri yanlış yakalamak | Önce spesifik route'ları tanımla |
| Parametre doğrulamasını atlamak | Constraint veya manuel doğrulama ekle |

---

## 6. Mini Quiz

**S1:** `:id` ile `*` farkı nedir?

**S2:** Neden doğrulama gerekir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Biri segment bazlı, diğeri geniş yakalama
**C2:** Beklenmeyen input'u kontrol etmek için

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`/assets/*` ve `/users/:id` için güvenli route örneği kur; test case ekle.

---

## Sonraki Ders

→ [Ders 2.3.5 — Route constraints](03-05-route-constraints-id-int-slug-alpha-uuid-uuid.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
