# Ders 9.6 — Plugin / Extension Mimarisi

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 8.3

---

## 1. Bu Nedir?

**Plugin mimarisi**, çekirdek uygulamayı değiştirmeden özellik eklemeyi sağlar. Go'da yaygın yaklaşımlar:

| Yaklaşım | Örnek | Esneklik |
|----------|-------|----------|
| **Interface + registry** | Hook sistemi | Orta |
| **Go plugin (.so)** | Dinamik yükleme | Yüksek, kırılgan |
| **WASM** | Sandboxed extension | Yüksek, yeni |
| **Webhook** | Dış entegrasyon | Düşük kod, yüksek latency |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Slack entegrasyonu, Jira sync gibi opsiyonel özellikler
- Müşteriye özel modül (enterprise)
- Açık ekosistem (TaskFlow marketplace hayali)

---

## 3. Nasıl Yapılır?

### Hook interface

```go
// internal/plugin/plugin.go
type Plugin interface {
    Name() string
    Init(app *fiber.App, deps Dependencies) error
}

type Dependencies struct {
    DB     *pgxpool.Pool
    Config *config.Config
    Events events.Bus
}

type Registry struct {
    plugins []Plugin
}

func (r *Registry) Register(p Plugin) {
    r.plugins = append(r.plugins, p)
}

func (r *Registry) InitAll(app *fiber.App, deps Dependencies) error {
    for _, p := range r.plugins {
        if err := p.Init(app, deps); err != nil {
            return fmt.Errorf("%s: %w", p.Name(), err)
        }
    }
    return nil
}
```

### Örnek Slack plugin

```go
type SlackPlugin struct{}

func (s *SlackPlugin) Name() string { return "slack" }

func (s *SlackPlugin) Init(app *fiber.App, deps plugin.Dependencies) error {
    deps.Events.Subscribe("comment.created", func(e events.Event) {
        postToSlackWebhook(e)
    })
    return nil
}
```

### main.go

```go
registry := plugin.NewRegistry()
if cfg.SlackWebhook != "" {
    registry.Register(&slack.SlackPlugin{})
}
registry.InitAll(app, deps)
```

### Feature flag ile plugin

```go
if featureFlags.IsEnabled("plugin.jira") {
    registry.Register(&jira.Plugin{})
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-6 -Force
cd alistirmalar/ders-9-6
go mod init ders-9-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Plugin / Extension Mimarisi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Plugin'e tüm DB erişimi | Minimal Dependencies interface |
| `.so` plugin production'da | Go version uyumu kırılgan; registry tercih |
| Plugin sırası belirsiz | Explicit priority field |
| Hata yutma | Init'te fail fast |
| Güvenlik: 3. parti kod | WASM sandbox veya webhook |

---

## 6. Mini Quiz

**S1:** Go `.so` plugin riski?

**S2:** Registry pattern avantajı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go versiyon uyumu; deploy karmaşıklığı.

**C2:** Compile-time güvenlik; açık plugin listesi.

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Plugin registry + 1 örnek plugin (webhook notifier).

---

## Sonraki Ders

→ [Ders 9.7 — Feature flag yönetimi](09-07-feature-flag-yonetimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
