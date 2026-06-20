# Ders 5.3.3 — OpenTelemetry — trace, metric, log

🔴 **Seviye:** İleri  
**Süre:** ~55 dk  
**Ön koşul:** Ders 5.3.2

---

## 1. Bu Nedir?

**OpenTelemetry (OTel)**, trace, metric ve log için vendor-neutral observability standardıdır. Go SDK + Fiber middleware ile span, counter ve histogram export edilir (Jaeger, OTLP collector vb.).

Üç sütun: **trace** (istek yolu), **metric** (sayısal KPI), **log** (olay detayı).
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tek vendor lock-in olmadan:

- gRPC/HTTP downstream span propagation
- RED metrikleri (Rate, Errors, Duration)
- SLO dashboard ve alert

---

## 3. Nasıl Yapılır?

### Temel OTel kurulum

```bash
go get go.opentelemetry.io/otel
go get go.opentelemetry.io/contrib/instrumentation/github.com/gofiber/fiber/otelfiber/v2
```

```go
import (
    "go.opentelemetry.io/otel"
    "go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracegrpc"
    sdktrace "go.opentelemetry.io/otel/sdk/trace"
    otelfiber "go.opentelemetry.io/contrib/instrumentation/github.com/gofiber/fiber/otelfiber/v2"
)

func initTracer(ctx context.Context) (*sdktrace.TracerProvider, error) {
    exp, err := otlptracegrpc.New(ctx)
    if err != nil {
        return nil, err
    }
    tp := sdktrace.NewTracerProvider(
        sdktrace.WithBatcher(exp),
    )
    otel.SetTracerProvider(tp)
    return tp, nil
}

func main() {
    ctx := context.Background()
    tp, _ := initTracer(ctx)
    defer tp.Shutdown(ctx)

    app := fiber.New()
    app.Use(otelfiber.Middleware())
    app.Get("/users/:id", func(c fiber.Ctx) error {
        _, span := otel.Tracer("api").Start(c.Context(), "fetchUser")
        defer span.End()
        return c.JSON(fiber.Map{"id": c.Params("id")})
    })
    _ = app.Listen(":3000")
}
```

| Sinyal | Örnek |
|--------|-------|
| Trace | HTTP span + custom span |
| Metric | request_duration histogram |
| Log | trace_id ile slog birleşimi |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-3 -Force
cd alistirmalar/ders-5-3-3
go mod init ders-5-3-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **trace, metric, log** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| TracerProvider shutdown unutma | defer tp.Shutdown |
| Span context downstream iletilmiyor | W3C traceparent header |
| Her satırda span — cardinality patlaması | Anlamlı operasyonlara span |
| Collector URL yanlış | OTEL_EXPORTER_OTLP_ENDPOINT |

---

## 6. Mini Quiz

**S1:** OTel üç sütun?

**S2:** otelfiber ne yapar?

**S3:** OTLP ne?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Trace, metric, log
**C2:** HTTP istekleri için otomatik span
**C3:** OpenTelemetry export protokolü

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

OTel + Jaeger minimal demo; ekran görüntüsü veya trace ID örneği README'de.

---

## Sonraki Ders

→ [Ders 5.3.4 — Prometheus metrik endpoint'i](05-03-04-prometheus-metrik-endpointi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
