# Ders 2.5.5 — Bind.All() — tüm kaynaklardan tek seferde

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.5.4

---

## 1. Bu Nedir?

`c.Bind().All(&struct)` query, params, reqHeader, cookie ve uygun body'yi tek seferde struct'a map eder.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Karmaşık endpoint'lerde ayrı ayrı Bind çağrısı unutkanlık hatası yaratır.
All() tek DTO ile tutarlı model sunar.

---

## 3. Nasıl Yapılır?

```go
type UpdateProfile struct {
    ID     int    `params:"id"`
    Name   string `json:"name"`
    Locale string `query:"locale"`
    Token  string `reqHeader:"Authorization"`
}

app.Put("/users/:id", func(c fiber.Ctx) error {
    var in UpdateProfile
    if err := c.Bind().All(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.JSON(in)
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
mkdir alistirmalar/ders-2-5-5 -Force
cd alistirmalar/ders-2-5-5
go mod init ders-2-5-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tüm kaynaklardan tek seferde** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Çakışan alan adlarında öncelik bilmemek | Tag'leri benzersiz kaynaklara dağıt |
| All() ile büyük body + çok query'de performansı yok saymak | Gerekirse ayrı Bind metodları kullan |

---

## 6. Mini Quiz

**S1:** Bind.All ne yapar?

**S2:** Ne zaman ayrı Bind?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tüm desteklenen kaynakları tek struct'a bağlar
**C2:** Yalnızca query veya yalnızca body gerektiğinde

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

RESTful update endpoint'inde All() kullan; eksik alan hatalarını test et.

---

## Sonraki Ders

→ [Ders 2.5.6 — Bind alt metodları](05-06-bind-query-bind-body-bind-uri-ayri-metodlar.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
