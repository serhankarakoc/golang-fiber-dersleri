# Ders 2.9.1 — View engine konfigürasyonu

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.8.5

---

## 1. Bu Nedir?

Fiber, sunucu tarafı HTML (veya benzeri) şablonları render etmek için `fiber.Config` içinde **view engine** kabul eder. Engine, `Views` arayüzünü implemente eder:

```go
type Views interface {
    Load() error
    Render(w io.Writer, name string, bind interface{}, layouts ...string) error
}
```

Uygulama başlarken Fiber engine'in `Load()` metodunu çağırarak şablonları parse eder.

| Config alanı | Görev |
|--------------|-------|
| `Views` | Template engine instance'ı |
| `ViewsLayout` | Varsayılan layout yolu (ör. `layouts/main`) |
| `PassLocalsToViews` | `c.Locals()` değerlerini şablona aktarma |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

SPA her projeye uygun değildir. Admin paneli, e-posta önizlemesi, SEO dostu landing page gibi senaryolarda sunucu tarafı render hızlı ve basittir. Fiber'ın view engine entegrasyonu ayrı bir frontend framework kurmadan HTML üretmeni sağlar.

---

## 3. Nasıl Yapılır?

### Temel kurulum (Go html/template)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/template/html/v2"
)

func main() {
    engine := html.New("./views", ".html")
    engine.Reload(true) // geliştirmede otomatik yeniden yükleme

    app := fiber.New(fiber.Config{
        Views:       engine,
        ViewsLayout: "layouts/main",
    })

    app.Get("/", func(c fiber.Ctx) error {
        return c.Render("index", fiber.Map{
            "Baslik": "Ana Sayfa",
        })
    })

    log.Fatal(app.Listen(":3000"))
}
```

### views/layouts/main.html

```html
<!DOCTYPE html>
<html>
<head><title>{{.Baslik}}</title></head>
<body>
    {{embed}}
</body>
</html>
```

### views/index.html

```html
<h1>{{.Baslik}}</h1>
<p>Merhaba, Fiber v3!</p>
```

### PassLocalsToViews

```go
app := fiber.New(fiber.Config{
    Views:             engine,
    PassLocalsToViews: true,
})

app.Use(func(c fiber.Ctx) error {
    c.Locals("Kullanici", "Serhan")
    return c.Next()
})

app.Get("/", func(c fiber.Ctx) error {
    // Şablonda {{.Kullanici}} kullanılabilir
    return c.Render("index", fiber.Map{"Baslik": "Profil"})
})
```

### Özel fonksiyon ekleme

```go
engine.AddFunc("BuyukHarf", strings.ToUpper)

engine.AddFuncMap(map[string]interface{}{
    "Tarih": func(t time.Time) string { return t.Format("02.01.2006") },
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `views/` klasör yapısını oluştur; layout + index şablonlarını yaz.
2. Uygulamayı çalıştır; tarayıcıda HTML çıktısını gör.
3. `PassLocalsToViews: true` ile middleware'den gelen değeri şablonda göster.
4. `AddFunc` ile bir string dönüşüm fonksiyonu ekle ve şablonda kullan.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Şablon yolunu yanlış vermek | `html.New("./views", ".html")` — dizin ve uzantı eşleşmeli |
| Layout'ta `{{embed}}` unutmak | Fiber layout sistemi `embed` ile içerik yerleştirir |
| `Load()` hatasını görmezden gelmek | Uygulama başlarken parse hatası varsa logu oku |
| Prod'da `Reload(true)` bırakmak | Üretimde `false`; performans için şablonlar bir kez yüklenir |
| Locals anahtar çakışması | `PassLocalsToViews` ile bind map anahtarlarını ayır |

---

## 6. Mini Quiz

**S1:** `Views` arayüzünün iki zorunlu metodu nedir?

**S2:** `ViewsLayout` ne işe yarar?

**S3:** `PassLocalsToViews: true` ne aktarır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Load()` ve `Render(...)`
**C2:** Varsayılan layout şablon yolu
**C3:** `c.Locals()` ile set edilen tüm değerleri şablona

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Layout'lu iki sayfalı (ana + hakkında) mini site kur. Middleware ile `AppAdi` local'ini tüm sayfalara geçir; footer'da göster.

---

## Sonraki Ders

→ [Ders 2.9.2 — HTML, Django, Handlebars, Pug, Jet, Mustache, Ace, Amber, Slim](09-02-html-django-handlebars-pug-jet-mustache-ace-amber-slim.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
