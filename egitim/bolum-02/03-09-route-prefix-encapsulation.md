# Ders 2.3.9 — Route — prefix encapsulation

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** 2.3.8

---

## 1. Bu Nedir?

`Route`, belirli bir prefix altında route tanımlarını kapsüllemeni sağlar.
`Group` benzeri düzenleme sunar ama farklı bir ifade tarzı ile.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Feature bazlı route kapsüllemesi, modüler mimari ve kod sahipliğini iyileştirir.

---

## 3. Nasıl Yapılır?

```go
app.Route("/billing", func(r fiber.Router) {
    r.Get("/invoices", listInvoices)
    r.Post("/invoices", createInvoice)
    r.Get("/invoices/:id<int>", getInvoice)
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
mkdir alistirmalar/ders-2-3-9 -Force
cd alistirmalar/ders-2-3-9
go mod init ders-2-3-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **prefix encapsulation** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Route içinde prefix'i tekrar tekrar yazmak | Kapsülleme avantajını kullan |
| Büyük route blokları | Feature altına parçala |

---

## 6. Mini Quiz

**S1:** `Route` neyi kapsüller?

**S2:** Ne zaman tercih edilir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Ortak prefix altındaki endpoint tanımlarını
**C2:** Feature odaklı modüler route tanımlarında

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`/crm` için `Route` tabanlı mini modül yaz; müşteri listeleme ve ekleme endpoint'i ekle.

---

## Sonraki Ders

→ [Ders 2.3.10 — Named routes](03-10-named-routes-getroute-route-url-params.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
