# Ders 2.9.3 — ReloadViews() — hot-reload

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.9.2

---

## 1. Bu Nedir?

`app.ReloadViews()`, yapılandırılmış view engine'in `Load()` metodunu **çalışma anında** yeniden çağırır. Şablon dosyalarını diskte değiştirdiğinde sunucuyu kapatıp açmadan güncel HTML'i görebilirsin.

```go
func (app *App) ReloadViews() error
```

Engine tarafında `engine.Reload(true)` geliştirme modunda otomatik izleme sağlar; `ReloadViews()` ise manuel veya dosya izleyici (watcher) ile tetiklenir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Geliştirme döngüsünü hızlandırır:

- CSS/HTML düzenlemesi → sayfayı yenile → anında sonuç
- Sunucu restart'ı port çakışması ve oturum kaybı riskini azaltır
- CI/CD öncesi şablon değişikliklerini canlı ortamda test route'u ile doğrulayabilirsin (dikkatli kullan)

Üretimde genelde `Reload(true)` kapalıdır; şablonlar deploy anında bir kez yüklenir.

---

## 3. Nasıl Yapılır?

### Engine Reload modu (geliştirme)

```go
engine := html.New("./views", ".html")
engine.Reload(true) // dosya değişince otomatik parse

app := fiber.New(fiber.Config{Views: engine})
```

### Manuel ReloadViews route'u

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/template/html/v2"
)

func main() {
    engine := html.New("./views", ".html")
    engine.Reload(true)

    app := fiber.New(fiber.Config{Views: engine})

    // Sadece geliştirmede aç
    if os.Getenv("APP_ENV") != "production" {
        app.Get("/dev/reload-views", func(c fiber.Ctx) error {
            if err := app.ReloadViews(); err != nil {
                return c.Status(500).JSON(fiber.Map{"hata": err.Error()})
            }
            return c.SendString("Sablonlar yeniden yuklendi")
        })
    }

    app.Get("/", func(c fiber.Ctx) error {
        return c.Render("index", fiber.Map{"Baslik": "Hot Reload"})
    })

    log.Fatal(app.Listen(":3000"))
}
```

### air / fsnotify ile otomasyon

```go
// watcher goroutine (geliştirme aracı)
watcher, _ := fsnotify.NewWatcher()
_ = watcher.Add("./views")

go func() {
    for range watcher.Events {
        if err := app.ReloadViews(); err != nil {
            log.Printf("reload hatasi: %v", err)
        }
    }
}()
```

### Hata durumları

| Durum | Sonuç |
|-------|-------|
| `Views` config boş | ReloadViews hata döner |
| Şablonda syntax hatası | Load() başarısız; hata mesajını oku |
| Prod'da reload route açık | Güvenlik riski; `APP_ENV` ile kapat |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Uygulamayı başlat; tarayıcıda ana sayfayı aç.
2. `views/index.html` içindeki metni değiştir.
3. `engine.Reload(true)` ile sayfayı yenile — değişiklik görünmeli.
4. `Reload(true)` kapat; `/dev/reload-views` endpoint'ini çağır; sonra yenile.
5. Bilerek bozuk HTML yaz; ReloadViews hata döndürüyor mu kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Prod'da reload route bırakmak | Ortam kontrolü veya route'u tamamen kaldır |
| Reload olmadan şablon değişikliği beklemek | `Reload(true)` veya manuel `ReloadViews()` |
| Parse hatasını görmezden gelmek | Terminal logunu oku; eski şablon kalabilir |
| Her istekte ReloadViews çağırmak | Performans felaketi; sadece dosya değişiminde tetikle |
| Views engine atanmadan ReloadViews | Önce `fiber.Config{Views: engine}` kur |

---

## 6. Mini Quiz

**S1:** `ReloadViews()` hangi engine metodunu çağırır?

**S2:** `engine.Reload(true)` ile `app.ReloadViews()` arasındaki fark?

**S3:** Üretimde neden otomatik reload kapalı tutulur?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Load()` — şablonları yeniden parse eder
**C2:** Engine.Reload dosya değişimini izler; ReloadViews manuel/programatik tetikler
**C3:** Performans, güvenlik ve deterministik deploy

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Geliştirme modunda `/dev/reload-views` route'lu, üretimde kapalı bir uygulama yaz. Şablon değiştir → reload → tarayıcıda doğrula akışını README'ye 4 adımda not et.

---

## Sonraki Ders

→ [Ders 2.9.4 — c.Render() — şablon render](09-04-c-render-sablon-render.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
