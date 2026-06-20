# Ders 2.5.6 — Bind.Query / Bind.Body / Bind.URI ayrı metodlar

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.5.5

---

## 1. Bu Nedir?

Granüler binding: `Bind().Query()`, `Bind().Body()`, `Bind().URI()`, `Bind().Header()`, `Bind().Cookie()` yalnızca seçilen kaynağı parse eder.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Performans ve net hata mesajı için gereksiz parse'tan kaçınırsın.
Farklı DTO'lar farklı katmanlara ayrılabilir.

---

## 3. Nasıl Yapılır?

```go
type QueryDTO struct {
    Page int `query:"page"`
}

type BodyDTO struct {
    Name string `json:"name"`
}

app.Post("/items", func(c fiber.Ctx) error {
    var q QueryDTO
    var b BodyDTO
    if err := c.Bind().Query(&q); err != nil {
        return err
    }
    if err := c.Bind().Body(&b); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"query": q, "body": b})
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
mkdir alistirmalar/ders-2-5-6 -Force
cd alistirmalar/ders-2-5-6
go mod init ders-2-5-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Bind.Query / Bind.Body / Bind.URI ayrı metodlar** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Body bind'i GET endpoint'ine koymak | HTTP semantiğine uygun kaynak seç |
| Header bind'de reqHeader tag unutmak | Struct tag `reqHeader` olmalı |

---

## 6. Mini Quiz

**S1:** Sadece query bind?

**S2:** URI bind ne içerir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.Bind().Query(&dto)`
**C2:** Route parametreleri

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Query + Body ayrı DTO'larla create-list endpoint çifti yaz.

---

## Sonraki Ders

→ [Ders 2.5.7 — Custom binder](05-07-custom-binder-registercustombinder.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
