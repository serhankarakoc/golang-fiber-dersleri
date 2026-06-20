# Ders 2.4.19 — FullPath, Route, OriginalURL, BaseURL

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.18

---

## 1. Bu Nedir?

URL introspection: `FullPath()` eşleşen route pattern, `Route()` metadata, `OriginalURL()` proxy öncesi URL, `BaseURL()` scheme+host tabanı.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Pagination link, canonical URL ve audit log üretiminde doğru base URL şarttır.
Reverse proxy arkasında OriginalURL/BaseURL farkını bilmek 404 link üretimini önler.

---

## 3. Nasıl Yapılır?

```go
app.Get("/api/v1/users/:id", func(c fiber.Ctx) error {
    route := c.Route()
    return c.JSON(fiber.Map{
        "fullPath":    c.FullPath(),
        "originalURL": c.OriginalURL(),
        "baseURL":     c.BaseURL(),
        "routeName":   route.Name,
        "path":        route.Path,
    })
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
mkdir alistirmalar/ders-2-4-19 -Force
cd alistirmalar/ders-2-4-19
go mod init ders-2-4-19
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **FullPath, Route, OriginalURL, BaseURL** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hard-coded http://localhost link üretmek | `BaseURL()` + path birleştir |
| FullPath ile gerçek path'i karıştırmak | FullPath pattern (`:id`), Path gerçek değer |

---

## 6. Mini Quiz

**S1:** Named route URL üretiminde hangi API?

**S2:** OriginalURL ne zaman farklı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Route()` + `route.URL(params)`
**C2:** Reverse proxy path rewrite kullanıldığında

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Sayfalama meta'sında `BaseURL()` ile next/prev link üreten handler yaz.

---

## Sonraki Ders

→ [Ders 2.4.20 — OverrideParam](04-20-overrideparam-parametre-gecersiz-kilma.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
