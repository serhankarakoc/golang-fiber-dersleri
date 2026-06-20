# Ders 1.7.11 — `log/slog` Çoklu Handler Desteği (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.10 — log ve slog](07-10-log-ve-log-slog-yapilandirilmis-loglama-handler-level.md)

---

## 1. Bu Nedir?

Go 1.26 ile `log/slog` paketine **`slog.NewMultiHandler`** eklendi. Bu fonksiyon, tek bir log kaydını **birden fazla Handler'a** aynı anda gönderir.

Günlük hayattan örnek:

> Tek hoparlörden iki yere ses vermek istiyorsun: salondaki kulaklık (JSON) ve kayıt cihazı (text dosya).  
> **MultiHandler** = ses dağıtıcı — bir kez konuşursun, her iki cihaz da alır.

```
Logger → MultiHandler → TextHandler (stdout, tüm seviyeler)
                      → JSONHandler (dosya, sadece ERROR)
```

Önceki çözüm `io.MultiWriter` idi — ama her hedefe **farklı format ve seviye** ayarlayamazdın. `MultiHandler` bunu çözer.

---

## 2. Neden Lazım?

| Senaryo | MultiHandler |
|---------|-------------|
| Dev: stdout text, prod: JSON dosya | Farklı handler, farklı level |
| Kritik hataları ayrı dosyaya | Error handler + genel handler |
| Audit log + uygulama logu | İki ayrı hedef |
| Lokal debug + uzak toplama | Çoklu sink |

Fiber uygulamasında geliştirme ortamında renkli text, production'da JSON + hata dosyası yaygın bir desendir.

---

## 3. Nasıl Yapılır?

### slog.NewMultiHandler — temel kullanım

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	stdout := slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{
		Level: slog.LevelDebug,
	})
	stderr := slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{
		Level: slog.LevelError,
	})

	multi := slog.NewMultiHandler(stdout, stderr)
	logger := slog.New(multi)

	logger.Debug("debug — sadece stdout text")     // stdout
	logger.Info("info — sadece stdout text")       // stdout
	logger.Error("hata — hem stdout hem stderr")   // ikisi de
}
```

### Farklı seviye, farklı hedef

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	genel := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
		Level: slog.LevelInfo,
	})
	kritik := slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{
		Level: slog.LevelError,
		AddSource: true,
	})

	logger := slog.New(slog.NewMultiHandler(genel, kritik))

	logger.Info("normal işlem", "id", 1)           // stdout
	logger.Error("kritik hata", "err", "timeout")  // stdout + stderr
}
```

### Dosyaya + stdout'a

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	logDosya, err := os.OpenFile("app.log", os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644)
	if err != nil {
		panic(err)
	}
	defer logDosya.Close()

	handlers := []slog.Handler{
		slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo}),
		slog.NewJSONHandler(logDosya, &slog.HandlerOptions{Level: slog.LevelWarn}),
	}

	logger := slog.New(slog.NewMultiHandler(handlers...))
	logger.Info("konsolda görünür, dosyada görünmez")
	logger.Warn("her iki yerde de görünür")

	os.Remove("app.log")
}
```

### SetDefault ile uygulama geneli

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	h1 := slog.NewTextHandler(os.Stdout, nil)
	h2 := slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{Level: slog.LevelError})
	slog.SetDefault(slog.New(slog.NewMultiHandler(h1, h2)))

	// Artık slog.Info global olarak multi handler kullanır
	slog.Info("global logger")
}
```

### WithAttrs ve WithGroup — tüm handler'lara yayılır

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	h1 := slog.NewTextHandler(os.Stdout, nil)
	h2 := slog.NewJSONHandler(os.Stderr, nil)
	multi := slog.NewMultiHandler(h1, h2)

	// WithAttrs her child handler'a uygulanır
	logger := slog.New(multi.WithAttrs([]slog.Attr{
		slog.String("servis", "api"),
	}))

	logger.Info("istek", "path", "/health")
}
```

### MultiHandler vs io.MultiWriter

| | `io.MultiWriter` | `slog.NewMultiHandler` |
|---|---|---|
| Format | Aynı byte her yere | Handler başına farklı format |
| Seviye | Yok | Handler başına `Level` |
| Attribute | Yok | `WithAttrs`, `WithGroup` |
| Kullanım | `log` paketi | `slog` |

---

## 4. Dene

### Adım 1: İki formatlı logger

`alistirmalar/ders-1-7-11` klasöründe:

```go
package main

import (
	"log/slog"
	"os"
)

func main() {
	text := slog.NewTextHandler(os.Stdout, nil)
	json := slog.NewJSONHandler(os.Stdout, nil)
	logger := slog.New(slog.NewMultiHandler(text, json))

	logger.Info("çift format testi", "versiyon", "1.26")
}
```

Çıktıda hem text hem JSON satırı görmelisin.

### Adım 2: Seviye ayrımı

Stdout `LevelInfo`, stderr `LevelError` — Warn sadece stdout'ta, Error ikisinde.

### Adım 3: Dosya + konsol

`app.log` dosyasına JSON, konsola text yaz; dosya içeriğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `io.MultiWriter` ile slog handler karıştırmak | Farklı seviye/format için `NewMultiHandler` |
| Dosya handler'ını kapatmadan program bitirmek | `defer logDosya.Close()` |
| Boş handler listesi | En az bir handler ver |
| MultiHandler'da tek handler'a özel attr | `WithAttrs` hepsine uygulanır; ayrı logger gerekir |
| Go 1.25'te `NewMultiHandler` aramak | Go 1.26+ gerekli |

---

## 6. Mini Quiz

**S1:** `slog.NewMultiHandler` hangi Go sürümünde eklendi?

**S2:** `MultiHandler.Enabled` ne zaman `true` döner?

**S3:** `io.MultiWriter` ile `NewMultiHandler` arasındaki temel fark?

**S4:** Error seviyesinde log, iki handler'a da (biri LevelInfo, biri LevelError) gider mi?

**S5:** `WithAttrs` çağrıldığında ne olur?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go 1.26.

**C2:** En az bir child handler'ın `Enabled` metodu `true` döndüğünde.

**C3:** MultiHandler handler başına farklı format ve seviye destekler.

**C4:** Sadece LevelError olan handler'a ve LevelInfo olan handler'a (Error >= Info).

**C5:** Her child handler'ın `WithAttrs` metodu çağrılır; yeni MultiHandler döner.

</details>

---

## 7. Ödev

**Görev:** Production-ready logger kurulumu:

- Handler 1: stdout, text, `LevelDebug` (dev ortamı)
- Handler 2: `errors.log` dosyası, JSON, `LevelError`, `AddSource: true`
- `NewMultiHandler` ile birleştir
- Info, Warn, Error logları yaz
- `errors.log` içinde sadece Error satırı olduğunu doğrula

**Başarı kriteri:** Konsolda 3 log, dosyada 1 JSON Error satırı.

---

## Sonraki Ders

→ [Ders 1.7.12 — `net/http` — Handler, ServeMux, Client](07-12-net-http-handler-servemux-client-request-response.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
