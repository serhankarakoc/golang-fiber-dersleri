# Ders 1.11.4 — Factory pattern

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Factory pattern**, nesne oluşturmayı **merkezi bir fonksiyona veya tipine** devreder. Çağıran, concrete tip adını bilmeden arayüz alır; factory doğru implementasyonu seçer.

```go
type Notifier interface {
    Gonder(ctx context.Context, mesaj string) error
}

func NewNotifier(tip string) (Notifier, error) {
    switch tip {
    case "email":
        return &EmailNotifier{}, nil
    case "sms":
        return &SMSNotifier{}, nil
    default:
        return nil, fmt.Errorf("bilinmeyen notifier: %s", tip)
    }
}
```

Go'da genelde **basit constructor fonksiyonları** (`NewXxx`) factory rolünü görür; OOP'deki devasa factory hiyerarşisi nadiren gerekir.

Analoji: **Otomat makinesi** — "A3" tuşuna basarsın; arka planda hangi içeceğin hazırlandığını bilmezsin, sadece `Notifier` alırsın.

---

## 2. Neden Lazım?

- **Yapılandırmaya göre seçim**: Config'ten `NOTIFIER=email`.
- **Bağımlılık gizleme**: `main` sadece arayüz görür.
- **Test**: Factory'ye stub geçmek veya doğrudan fake implementasyon enjekte etmek kolay.
- **Genişleme**: Yeni tip eklemek tek switch/registry noktasında.

Logger driver, storage backend (S3 vs local), payment provider seçiminde factory yaygındır.

---

## 3. Nasıl Yapılır?

### Arayüz ve implementasyonlar

```go
// notify/notify.go
package notify

import "context"

type Notifier interface {
    Gonder(ctx context.Context, mesaj string) error
}

type EmailNotifier struct {
    SMTPHost string
}

func (e *EmailNotifier) Gonder(ctx context.Context, msg string) error {
    // SMTP gonderimi simule
    return nil
}

type SMSNotifier struct {
    Provider string
}

func (s *SMSNotifier) Gonder(ctx context.Context, msg string) error {
    return nil
}

type LogNotifier struct{}

func (l *LogNotifier) Gonder(ctx context.Context, msg string) error {
    log.Println("[NOTIFY]", msg)
    return nil
}
```

### String tabanlı factory

```go
func NewNotifier(tip string, cfg Config) (Notifier, error) {
    switch strings.ToLower(tip) {
    case "email":
        return &EmailNotifier{SMTPHost: cfg.SMTPHost}, nil
    case "sms":
        return &SMSNotifier{Provider: cfg.SMSProvider}, nil
    case "log":
        return &LogNotifier{}, nil
    default:
        return nil, fmt.Errorf("desteklenmeyen tip: %q", tip)
    }
}
```

### Registry factory (genişletilebilir)

```go
type Factory func(Config) (Notifier, error)

var registry = map[string]Factory{
    "email": func(c Config) (Notifier, error) {
        return &EmailNotifier{SMTPHost: c.SMTPHost}, nil
    },
    "sms": func(c Config) (Notifier, error) {
        return &SMSNotifier{Provider: c.SMSProvider}, nil
    },
}

func Register(name string, f Factory) {
    registry[name] = f
}

func NewNotifier(name string, cfg Config) (Notifier, error) {
    f, ok := registry[name]
    if !ok {
        return nil, fmt.Errorf("kayitli degil: %s", name)
    }
    return f(cfg)
}
```

Plugin veya init() ile kayıt eklenebilir — dikkatli kullan.

### main'de kullanım

```go
func main() {
    cfg := loadConfig()
    n, err := notify.NewNotifier(cfg.NotifierType, cfg)
    if err != nil {
        log.Fatal(err)
    }
    _ = n.Gonder(context.Background(), "Merhaba")
}
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. `notify` paketinde üç `Notifier` implementasyonu yaz.
2. `NewNotifier` factory ile config'ten seçim yap.
3. Bilinmeyen tip için hata testi yaz.
4. Registry versiyonuna `webhook` ekle; `Register` ile kaydet.
5. Factory olmadan `main`'de concrete tip kullanımını karşılaştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Dev factory hiyerarşisi | Go'da gereksiz | Basit `New` + switch |
| Her tip için global singleton | Test zor | DI ile factory inject |
| Hata yerine nil dönmek | Panic riski | `(Notifier, error)` |
| init()'te ağır iş | Startup yavaş | Lazy init |
| Factory'de iş kuralı | SRP ihlali | Sadece oluşturma |

---

## 6. Mini Quiz

**S1:** Go'da factory genelde nasıl ifade edilir?  
**S2:** Registry pattern ne zaman faydalı?  
**S3:** Factory'nin döndürmesi gereken tip?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `NewXxx(...)` constructor fonksiyonları veya `NewNotifier(tip)` switch.  
**C2:** Çok sayıda plugin/backend dinamik kayıt gerektiğinde.  
**C3:** Concrete değil, arayüz (`Notifier`) — çağıran implementasyonu bilmez.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Config dosyasından (`JSON`) notifier tipi okuyan factory yaz.
- Tablo güdümlü factory testi: geçerli tipler + bilinmeyen tip.
- Factory vs DI container (wire, fx) — kısa karşılaştırma.
- Commit mesajı: `ders 1.11.4: notifier factory pattern`

---

## Sonraki Ders

→ [Ders 1.11.5 — Interface segregation — küçük arayüzler](11-05-interface-segregation-kucuk-arayuzler.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
