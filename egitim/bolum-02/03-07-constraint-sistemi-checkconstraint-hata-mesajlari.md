# Ders 2.3.7 — Constraint sistemi — CheckConstraint, hata mesajları

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.6

---

## 1. Bu Nedir?

Constraint sistemi route eşleşmesini kontrol eder; `CheckConstraint` yaklaşımı ile doğrulama sonucunu net yönetirsin.
Amaç: kullanıcıya anlaşılır hata mesajı verebilmek.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

"404 oldu geçti" yaklaşımı yerine neden eşleşmediğini izleyebilmek debug süresini azaltır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/age/:v<int>", func(c fiber.Ctx) error {
    // Route sadece int ile eşleştiği için parse riski azaldı
    return c.SendString("yas parametresi gecerli")
})

app.Use(func(c fiber.Ctx) error {
    return c.Status(404).JSON(fiber.Map{"hata": "constraint veya route eslesmedi"})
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
mkdir alistirmalar/ders-2-3-7 -Force
cd alistirmalar/ders-2-3-7
go mod init ders-2-3-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **CheckConstraint, hata mesajları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint hatasını generic 500'e çevirmek | 404/400 semantiğini koru |
| Kullanıcıya teknik iç detay dökmek | Mesajı sade ve güvenli tut |

---

## 6. Mini Quiz

**S1:** Constraint başarısızlığında tipik sonuç?

**S2:** Neden özel hata mesajı faydalı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Route eşleşmez
**C2:** Tanı ve kullanıcı deneyimi iyileşir

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Constraint kaynaklı başarısızlıkları sayan bir metrik middleware'i yaz.

---

## Sonraki Ders

→ [Ders 2.3.8 — RouteChain](03-08-routechain-express-tarzi-handler-zinciri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
