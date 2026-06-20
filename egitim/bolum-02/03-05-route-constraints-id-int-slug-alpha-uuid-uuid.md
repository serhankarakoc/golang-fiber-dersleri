# Ders 2.3.5 — Route constraints — :id<int>, :slug<alpha>, :uuid<uuid>

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.4

---

## 1. Bu Nedir?

Constraint'ler route seviyesinde giriş doğrulaması sağlar.
Path parametresi daha route aşamasında filtrelenir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Geçersiz path'lerin handler'a kadar gelmesini engeller; hata yönetimi sadeleşir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/users/:id<int>", func(c fiber.Ctx) error {
    return c.SendString("numeric id: " + c.Params("id"))
})

app.Get("/posts/:slug<alpha>", func(c fiber.Ctx) error {
    return c.SendString("alpha slug: " + c.Params("slug"))
})

app.Get("/orders/:uuid<uuid>", func(c fiber.Ctx) error {
    return c.SendString("uuid ok")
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
mkdir alistirmalar/ders-2-3-5 -Force
cd alistirmalar/ders-2-3-5
go mod init ders-2-3-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **:id<int>, :slug<alpha>, :uuid<uuid>** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint'e güvenip tüm iş kuralını atlamak | İş kuralı doğrulaması yine handler'da olmalı |
| Yanlış constraint seçmek | Veri tipine uygun kural belirle |

---

## 6. Mini Quiz

**S1:** Constraint neyi azaltır?

**S2:** `:id<int>` başarısızsa ne olur?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Erken aşamada geçersiz route eşleşmelerini
**C2:** Route eşleşmez, diğer route/404 devreye girer

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Kendi API'nde en az 4 path parametresini constraint ile güncelle.

---

## Sonraki Ders

→ [Ders 2.3.6 — RegisterCustomConstraint](03-06-custom-constraints-registercustomconstraint.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
