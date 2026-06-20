# Ders 5.3.7 — Sentry ile hata raporlama

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.3.6

---

## 1. Bu Nedir?

**Sentry**, runtime hatalarını (panic, unhandled error) merkezi dashboard'da toplar — stack trace, release, kullanıcı context ve breadcrumb ile. Go SDK + Fiber recover middleware entegrasyonu yaygındır.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Log her hatayı yakalamaz:

- Panic stack'i otomatik gruplama
- Release regression (v1.2.3'te yeni hata)
- Alert → Slack/PagerDuty

---

## 3. Nasıl Yapılır?

```bash
go get github.com/getsentry/sentry-go
```

```go
import (
    "github.com/getsentry/sentry-go"
    sentryfiber "github.com/getsentry/sentry-go/fiber"
)

func main() {
    _ = sentry.Init(sentry.ClientOptions{
        Dsn:              os.Getenv("SENTRY_DSN"),
        Environment:      os.Getenv("ENV"),
        TracesSampleRate: 0.2,
    })
    defer sentry.Flush(2 * time.Second)

    app := fiber.New()
    app.Use(sentryfiber.New(sentryfiber.Options{}))

    app.Get("/panic", func(c fiber.Ctx) error {
        panic("kasıtlı panic test")
    })

    app.Get("/error", func(c fiber.Ctx) error {
        return fiber.NewError(500, "iş hatası")
    })

    _ = app.Listen(":3000")
}
```

### Context zenginleştirme

```go
sentry.ConfigureScope(func(scope *sentry.Scope) {
    scope.SetTag("request_id", requestid.FromContext(c))
    scope.SetUser(sentry.User{ID: userID})
})
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-7 -Force
cd alistirmalar/ders-5-3-7
go mod init ders-5-3-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Sentry ile hata raporlama** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| DSN repo'da | Env variable kullan |
| Sample rate %100 yüksek trafik | TracesSampleRate ayarla |
| PII Sentry'ye | BeforeSend hook ile filtrele |
| Recover middleware yok | sentryfiber veya recover + Capture |

---

## 6. Mini Quiz

**S1:** Sentry ne toplar?

**S2:** DSN ne?

**S3:** TracesSampleRate?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Panic ve unhandled error + context
**C2:** Proje ingest URL + key
**C3:** Performance trace örnekleme oranı

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Sentry entegrasyonu + BeforeSend PII maskeleme örneği kodu.

---

## Sonraki Ders

→ [Ders 5.3.8 — Go 1.26 goroutine leak profili](05-03-08-go-126-goroutine-leak-profili.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
