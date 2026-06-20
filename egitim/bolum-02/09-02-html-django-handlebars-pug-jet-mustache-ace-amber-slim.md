# Ders 2.9.2 — HTML, Django, Handlebars, Pug, Jet, Mustache, Ace, Amber, Slim

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.9.1

---

## 1. Bu Nedir?

Fiber ekibi `github.com/gofiber/template` monorepo'sunda birden fazla şablon motorunu `Views` arayüzüne sarar. Desteklenen motorlar:

| Motor | Paket | Uzantı | Sözdizimi |
|-------|-------|--------|-----------|
| HTML | `template/html/v2` | `.html` | Go `html/template` |
| Django | `template/django/v3` | `.django` | Django/Jinja benzeri |
| Handlebars | `template/handlebars/v2` | `.hbs` | `{{#each}}`, `{{.}}` |
| Pug | `template/pug/v2` | `.pug` | Girintili, minimal |
| Jet | `template/jet/v2` | `.jet` | Go-native, hızlı |
| Mustache | `template/mustache/v2` | `.mustache` | Logic-less |
| Ace | `template/ace/v2` | `.ace` | Ace markup |
| Amber | `template/amber/v2` | `.amber` | Haml benzeri |
| Slim | `template/slim/v2` | `.slim` | Ruby Slim benzeri |

Hepsi aynı `fiber.Config{Views: engine}` deseniyle bağlanır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Takımın bildiği şablon dilini seçebilirsin:

- **HTML:** Go geliştiricileri için en doğal; ek öğrenme yok.
- **Handlebars/Pug:** Frontend geçmişi olanlar için tanıdık.
- **Jet:** Performans kritik sayfalarda hızlı derleme.
- **Mustache:** Mantıksız şablon; tasarımcı-geliştirici ayrımı net.

Motor değiştirmek route handler kodunu etkilemez; sadece engine satırı değişir.

---

## 3. Nasıl Yapılır?

### HTML (Go stdlib)

```go
import "github.com/gofiber/template/html/v2"

engine := html.New("./views", ".html")
```

### Django

```go
import "github.com/gofiber/template/django/v3"

engine := django.New("./views", ".django")
```

`views/index.django`:

```django
{% extends "layouts/main.django" %}
{% block content %}
<h1>{{ Baslik }}</h1>
{% endblock %}
```

### Handlebars

```go
import "github.com/gofiber/template/handlebars/v2"

engine := handlebars.New("./views", ".hbs")
```

`views/list.hbs`:

```handlebars
<ul>
{{#each Ogeler}}
  <li>{{this}}</li>
{{/each}}
</ul>
```

### Pug

```go
import "github.com/gofiber/template/pug/v2"

engine := pug.New("./views", ".pug")
```

`views/index.pug`:

```pug
extends layouts/main

block content
  h1= Baslik
  p Merhaba Fiber
```

### Jet

```go
import "github.com/gofiber/template/jet/v2"

engine := jet.New("./views", ".jet")
```

### Mustache, Ace, Amber, Slim

```go
import (
    "github.com/gofiber/template/mustache/v2"
    "github.com/gofiber/template/ace/v2"
    "github.com/gofiber/template/amber/v2"
    "github.com/gofiber/template/slim/v2"
)

mustacheEngine := mustache.New("./views", ".mustache")
aceEngine      := ace.New("./views", ".ace")
amberEngine    := amber.New("./views", ".amber")
slimEngine     := slim.New("./views", ".slim")
```

### Ortak handler (motor bağımsız)

```go
func anaSayfa(c fiber.Ctx) error {
    return c.Render("index", fiber.Map{
        "Baslik": "Ürünler",
        "Ogeler": []string{"Go", "Fiber", "Template"},
    })
}

// Hangi engine seçilirse seçilsin aynı handler çalışır
app := fiber.New(fiber.Config{Views: engine})
app.Get("/", anaSayfa)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Aynı `fiber.Map` verisiyle HTML ve Handlebars engine'lerini sırayla dene.
2. Pug ile layout + block yapısını kur.
3. Handlebars'ta `{{#each}}` ile liste render et.
4. Jet veya Django'dan birini seçip `extends/block` kalıtımını uygula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Yanlış dosya uzantısı | Engine oluştururken uzantı şablon dosyalarıyla eşleşmeli |
| Django v2 import (v3 projede) | `django/v3` kullan |
| Pug girinti hatası | Boşluk/tab karıştırma; tutarlı girinti |
| Handlebars'ta büyük/küçük harf | `{{.Baslik}}` bind map anahtarıyla aynı olmalı |
| İki farklı motoru aynı Views'e atamak | Tek engine; farklı motor için ayrı app veya manuel render |

---

## 6. Mini Quiz

**S1:** Logic-less (mantıksız) şablon motoru hangisi?

**S2:** Ruby Slim sözdizimine en yakın Fiber motoru?

**S3:** Engine değişince handler'da ne değişmez?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Mustache
**C2:** Slim
**C3:** `c.Render(name, bind)` imzası ve route kodu

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Aynı veri modelini (`Urunler []string`) HTML ve Handlebars ile render eden iki küçük branch oluştur. Çıktıyı diff ile karşılaştır; hangi motoru tercih ettiğini 3 cümleyle yaz.

---

## Sonraki Ders

→ [Ders 2.9.3 — ReloadViews() — hot-reload](09-03-reloadviews-hot-reload.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
