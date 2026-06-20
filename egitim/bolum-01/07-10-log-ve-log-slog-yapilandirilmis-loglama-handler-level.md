# Ders 1.7.10 — `log` ve `log/slog` — Yapılandırılmış Loglama, Handler, Level

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.9 — encoding/xml ve csv](07-09-encoding-xml-encoding-csv.md)

---

## 1. Bu Nedir?

Go'da iki loglama katmanı var:

- **`log`** — klasik, basit metin logları (Go 1.0'dan beri)
- **`log/slog`** — yapılandırılmış (structured) loglama (Go 1.21+)

`slog` her log kaydına **seviye (level)**, **mesaj** ve **key-value attribute** ekler — JSON veya text formatında.

Günlük hayattan örnek:

> Eski `log` = deftere serbest el not: "bir şey oldu".  
> `slog` = form doldurmak: seviye=ERROR, kullanici=serhan, sure=150ms — makine okuyabilir.

```
slog.Info("istek tamamlandi", "durum", 200, "sure_ms", 45)
→ {"time":"...","level":"INFO","msg":"istek tamamlandi","durum":200,"sure_ms":45}
```

---

## 2. Neden Lazım?

| Senaryo | Paket |
|---------|-------|
| Hızlı debug | `log` |
| Production loglama | `slog` |
| Log aggregation (ELK, Loki) | `slog` JSON handler |
| Seviye filtreleme | `slog.Level` |
| Özel format / hedef | `slog.Handler` |

Fiber middleware'de istek logları `slog` ile yapılandırılmış formatta tutulabilir.

---

## 3. Nasıl Yapılır?

### Klasik log paketi

```go
package main

import (
	"log"
	"os"
)

func main() {
	log.SetOutput(os.Stdout)
	log.SetPrefix("[API] ")
	log.SetFlags(log.Ldate | log.Ltime | log.Lshortfile)

	log.Println("Sunucu başladı")
	log.Printf("Port: %d", 3000)
	log.Fatal("kritik hata") // log + os.Exit(1)
}
```

### slog.Default — hızlı başlangıç

```go
package main

import (
	"log/slog"
)

func main() {
	slog.Info("sunucu başladı")
	slog.Warn("bellek kullanımı yüksek", "yuzde", 85)
	slog.Error("veritabanı bağlantısı koptu", "err", "connection reset")
}
```

### slog.NewTextHandler — insan okunabilir

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	handler := slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{
		Level: slog.LevelDebug,
	})
	logger := slog.New(handler)

	logger.Debug("debug mesajı görünür")
	logger.Info("istek alındı", "method", "GET", "path", "/api/users")
}
```

### slog.NewJSONHandler — makine okunabilir

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	handler := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
		Level: slog.LevelInfo,
		AddSource: true,
	})
	logger := slog.New(handler)

	logger.Info("kullanıcı girişi",
		slog.String("kullanici", "serhan"),
		slog.Int("id", 42),
		slog.Bool("admin", false),
	)
}
```

### Log seviyeleri

```go
package main

import (
	"log/slog"
)

func main() {
	// LevelDebug < LevelInfo < LevelWarn < LevelError
	slog.SetLogLoggerLevel(slog.LevelWarn)

	slog.Debug("görünmez") // filtrelendi
	slog.Warn("görünür")
	slog.Error("görünür")
}
```

### slog.With — bağlamlı logger

```go
package main

import (
	"log/slog"
)

func main() {
	reqLogger := slog.With("request_id", "abc-123", "ip", "192.168.1.1")
	reqLogger.Info("istek başladı")
	reqLogger.Info("istek bitti", "durum", 200)
	// Her iki logda da request_id ve ip var
}
```

### slog.WithGroup — iç içe attribute

```go
package main

import (
	"log/slog"
)

func main() {
	logger := slog.WithGroup("http").With("method", "POST", "path", "/api/login")
	logger.Info("istek işlendi", "durum", 200)
}
```

### slog.LogAttrs — tip güvenli attribute

```go
package main

import (
	"log/slog"
	"time"
)

func main() {
	slog.LogAttrs(nil, slog.LevelInfo, "işlem tamam",
		slog.String("islem", "odeme"),
		slog.Duration("sure", 150*time.Millisecond),
		slog.Int("tutar", 9999),
	)
}
```

### Özel Handler — Handler arayüzü

```go
// Handler interface:
// Enabled(ctx, level) bool
// Handle(ctx, record) error
// WithAttrs(attrs) Handler
// WithGroup(name) Handler
```

---

## 4. Dene

### Adım 1: JSON logger kur

`alistirmalar/ders-1-7-10` klasöründe:

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	h := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo})
	logger := slog.New(h)

	logger.Info("health check", "durum", "ok", "port", 3000)
}
```

### Adım 2: Seviye filtresi testi

`Level: slog.LevelError` ile Debug, Info, Warn yaz — sadece Error görünmeli.

### Adım 3: With ile request context

```go
l := slog.With("servis", "user-api")
l.Info("kullanıcı bulundu", "id", 1)
l.Warn("cache miss", "key", "user:1")
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `slog.Info("msg", err)` — tek argüman | Key-value çift olmalı: `"err", err` |
| `log.Fatal` sonrası defer beklemek | `Fatal` = log + `os.Exit(1)` |
| Production'da `LevelDebug` | Log hacmi patlar; Info veya Warn |
| `fmt.Sprintf` ile slog mesajı | Attribute kullan: `slog.String("id", id)` |
| Global `slog.SetDefault` yarışı | Testlerde handler'ı inject et |

---

## 6. Mini Quiz

**S1:** `slog` hangi Go sürümünde eklendi?

**S2:** `slog.Info("msg", "key")` geçerli mi? Neden?

**S3:** `HandlerOptions.Level` ne yapar?

**S4:** `slog.With` ne döndürür?

**S5:** `log` ile `slog` arasındaki temel fark nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go 1.21.

**C2:** Hayır — attribute value eksik; çift sayıda key-value gerekir.

**C3:** Bu seviyenin altındaki logları filtreler.

**C4:** Attribute'ları önceden bağlanmış yeni bir `*slog.Logger`.

**C5:** `log` düz metin; `slog` yapılandırılmış key-value + seviye + handler sistemi.

</details>

---

## 7. Ödev

**Görev:** HTTP istek logger simülasyonu:

- JSON handler ile logger oluştur
- `slog.With("request_id", uuid)` ile context logger
- Info: istek başladı (method, path)
- Info: istek bitti (durum, sure_ms)
- Error: 500 durumunda hata logu
- `Level: Info` ile Debug logunun filtrelendiğini göster

**Başarı kriteri:** JSON çıktıda tüm attribute'lar parse edilebilir olsun.

---

## Sonraki Ders

→ [Ders 1.7.11 — `log/slog` çoklu handler desteği (Go 1.26)](07-11-log-slog-coklu-handler-destegi-go-1-26.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
