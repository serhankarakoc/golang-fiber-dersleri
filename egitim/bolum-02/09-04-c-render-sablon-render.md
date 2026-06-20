# Ders 2.9.4 — c.Render() — şablon render

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.9.3

---

## 1. Bu Nedir?

`c.Render()`, handler içinden view engine'e şablon adı ve veri göndererek HTTP yanıt gövdesini üretir:

```go
func (c Ctx) Render(name string, bind Map, layouts ...string) error
```

- `name`: Şablon dosya adı (uzantısız, ö. `index`)
- `bind`: Şablona aktarılacak veri (`fiber.Map` veya struct)
- `layouts`: Varsayılan `ViewsLayout`'u geçersiz kılan ek layout yolları

Fiber, engine'in `Render` metodunu çağırır ve sonucu istemciye yazar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

JSON API'nin yanında HTML sayfa döndürmek için tek satırlık, tip güvenli bir API sunar. Layout geçişi, farklı sayfa tipleri (admin vs public) ve hata sayfaları aynı mekanizmayla yönetilir.

---

## 3. Nasıl Yapılır?

### Basit render

```go
app.Get("/", func(c fiber.Ctx) error {
    return c.Render("index", fiber.Map{
        "Baslik":     "Go Fiber Template",
        "Aciklama":   "Ornek sablon",
        "Selamlama":  "Merhaba, Dunya!",
    })
})
```

### Struct ile bind

```go
type Sayfa struct {
    Baslik string
    Ogeler []string
}

app.Get("/liste", func(c fiber.Ctx) error {
    return c.Render("liste", fiber.Map{
        "Baslik": "Urunler",
        "Ogeler": []string{"Kitap", "Kalem"},
    })
    // veya exported struct alanlarıyla doğrudan struct geçilebilir
})
```

### Alternatif layout

```go
// Varsayılan: ViewsLayout = "layouts/main"
app.Get("/admin", func(c fiber.Ctx) error {
    return c.Render("dashboard", fiber.Map{
        "Kullanici": "admin",
    }, "layouts/admin") // bu layout kullanılır
})
```

### Status kodu + render

```go
app.Get("/404-sayfa", func(c fiber.Ctx) error {
    c.Status(404)
    return c.Render("errors/404", fiber.Map{
        "Mesaj": "Sayfa bulunamadi",
    })
})
```

### PassLocalsToViews ile birlikte

```go
app.Use(func(c fiber.Ctx) error {
    c.Locals("Yil", time.Now().Year())
    return c.Next()
})

app.Get("/", func(c fiber.Ctx) error {
    return c.Render("index", fiber.Map{"Baslik": "Ana"})
    // Sablonda {{.Yil}} middleware'den gelir
})
```

### Tam örnek

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/template/html/v2"
)

func main() {
    engine := html.New("./views", ".html")

    app := fiber.New(fiber.Config{
        Views:       engine,
        ViewsLayout: "layouts/main",
    })

    app.Get("/", func(c fiber.Ctx) error {
        return c.Render("index", fiber.Map{
            "Baslik":    "Fiber v3 Render",
            "Aciklama":  "c.Render() ornegi",
            "Selamlama": "Merhaba!",
        })
    })

    app.Get("/hakkimda", func(c fiber.Ctx) error {
        return c.Render("hakkimda", fiber.Map{
            "Baslik": "Hakkimda",
        }, "layouts/minimal")
    })

    log.Fatal(app.Listen(":3000"))
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. İki farklı layout (`main`, `minimal`) ile aynı bind verisini render et.
2. 404 status ile hata şablonu döndür.
3. `PassLocalsToViews` açıkken middleware verisinin şablonda göründüğünü doğrula.
4. Olmayan şablon adı ver; hata mesajını incele.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `.html` uzantısıyla render | Uzantısız ad kullan: `"index"` not `"index.html"` |
| Bind anahtarı ile şablon uyumsuzluğu | `{{.Baslik}}` ↔ `fiber.Map{"Baslik": ...}` |
| Layout path yanlış | `layouts/main` — views köküne göre relative |
| JSON ve HTML karıştırmak | HTML için `Render`, API için `JSON` |
| Views config unutmak | `fiber.New(fiber.Config{Views: engine})` zorunlu |

---

## 6. Mini Quiz

**S1:** `c.Render` üçüncü parametre (`layouts ...string`) ne yapar?

**S2:** Handler'da şablon adı nasıl verilir (uzantılı mı)?

**S3:** `PassLocalsToViews` false iken middleware local'leri şablona gider mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Varsayılan ViewsLayout yerine belirtilen layout'u kullanır
**C2:** Uzantısız: `"index"`, `"errors/404"`
**C3:** Hayır; sadece bind map/struct gider

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Ana sayfa + hakkında + 404 şablonlu üç route'lu site yap. Admin sayfası farklı layout kullansın; footer'da middleware'den gelen yıl görünsün.

---

## Sonraki Ders

→ [Ders 2.10.1 — Extractor pattern nedir?](10-01-extractor-pattern-nedir.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
