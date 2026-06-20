# Ders 5.3.4 — Prometheus metrik endpoint'i

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.3.3

---

## 1. Bu Nedir?

**Prometheus**, pull tabanlı metrik toplama sistemidir. Fiber uygulaması `/metrics` endpoint'inde Prometheus text formatında counter, gauge ve histogram sunar.

`prometheus/client_golang` + custom middleware ile HTTP metrikleri export edilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Alerting ve kapasite:

- `http_requests_total`, `http_request_duration_seconds`
- Error rate spike alert
- Grafana dashboard veri kaynağı (5.3.5)

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/prometheus/client_golang/prometheus"
    "github.com/prometheus/client_golang/prometheus/promauto"
    "github.com/prometheus/client_golang/prometheus/promhttp"
    "github.com/gofiber/adaptor/v2"
)

var (
    reqTotal = promauto.NewCounterVec(
        prometheus.CounterOpts{Name: "http_requests_total", Help: "Toplam HTTP istek"},
        []string{"method", "path", "status"},
    )
    reqDuration = promauto.NewHistogramVec(
        prometheus.HistogramOpts{Name: "http_request_duration_seconds", Help: "İstek süresi"},
        []string{"method", "path"},
    )
)

func MetricsMiddleware() fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        status := fmt.Sprintf("%d", c.Response().StatusCode())
        path := c.Route().Path // cardinality için route pattern
        reqTotal.WithLabelValues(c.Method(), path, status).Inc()
        reqDuration.WithLabelValues(c.Method(), path).Observe(time.Since(start).Seconds())
        return err
    }
}

app.Use(MetricsMiddleware())
app.Get("/metrics", adaptor.HTTPHandler(promhttp.Handler()))
```

### Cardinality uyarısı

`/users/1`, `/users/2` ayrı label **yapma** — `c.Route().Path` kullan.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-4 -Force
cd alistirmalar/ders-5-3-4
go mod init ders-5-3-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Prometheus metrik endpoint'i** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Yüksek cardinality label | Route pattern veya sınırlı enum |
| /metrics public | Internal network veya auth |
| Histogram bucket ayarsız | SLO latency'e göre bucket seç |
| promhttp adaptör unutma | adaptor.HTTPHandler kullan |

---

## 6. Mini Quiz

**S1:** Prometheus pull ne demek?

**S2:** Counter vs Gauge?

**S3:** Neden route pattern label?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Prometheus sunucusu /metrics'i scrape eder
**C2:** Counter artar; gauge anlık değer
**C3:** Cardinality kontrolü

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Prometheus middleware + örnek scrape çıktısı; 3 metrik açıklaması README'de.

---

## Sonraki Ders

→ [Ders 5.3.5 — Grafana dashboard (temel)](05-03-05-grafana-dashboard-temel.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
