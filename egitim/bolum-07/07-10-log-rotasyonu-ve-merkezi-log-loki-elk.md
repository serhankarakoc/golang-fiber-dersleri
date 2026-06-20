# Ders 7.10 — Log Rotasyonu ve Merkezi Log (Loki/ELK)

🟡 **Seviye:** Orta–İleri  
**Süre:** ~35 dakika  
**Ön koşul:** Bölüm 5.3 (slog), Ders 7.1

---

## 1. Bu Nedir?

**Merkezi loglama**, dağıtık pod'lardan gelen logları tek yerde toplar, arar ve analiz eder.

İki popüler stack:

| Stack | Bileşenler | Güçlü yön |
|-------|------------|-----------|
| **ELK** | Elasticsearch + Logstash/Fluentd + Kibana | Full-text search, analitik |
| **Loki** | Grafana Loki + Promtail + Grafana | Prometheus mantığı, düşük maliyet |

12-factor XI: **Logları event stream olarak stdout'a yaz** — dosyaya değil.

```
Fiber pod → stdout (JSON) → Promtail → Loki → Grafana
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- 10 pod'da `kubectl logs` yeterli değil
- Incident: "3 saat önce user X ne yaptı?" → correlation ID ile arama
- Compliance: audit log retention
- Container restart → dosya log kaybolur; stdout kubelet tarafından toplanır

---

## 3. Nasıl Yapılır?

### Fiber + slog JSON stdout

```go
// internal/logger/logger.go
package logger

import (
    "log/slog"
    "os"
)

func New(env string) *slog.Logger {
    level := slog.LevelInfo
    if env != "production" {
        level = slog.LevelDebug
    }

    handler := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
        Level: level,
        ReplaceAttr: func(groups []string, a slog.Attr) slog.Attr {
            if a.Key == slog.TimeKey {
                return slog.String("timestamp", a.Value.Time().UTC().Format(time.RFC3339Nano))
            }
            return a
        },
    })
    return slog.New(handler)
}
```

### Correlation ID middleware

```go
func RequestIDLogger(log *slog.Logger) fiber.Handler {
    return func(c fiber.Ctx) error {
        reqID := c.Get("X-Request-ID", uuid.NewString())
        c.Set("X-Request-ID", reqID)

        start := time.Now()
        err := c.Next()

        log.Info("request",
            "request_id", reqID,
            "method", c.Method(),
            "path", c.Path(),
            "status", c.Response().StatusCode(),
            "duration_ms", time.Since(start).Milliseconds(),
            "ip", c.IP(),
        )
        return err
    }
}
```

### Promtail → Loki (Kubernetes)

```yaml
# promtail-config.yaml
clients:
  - url: http://loki:3100/loki/api/v1/push

scrape_configs:
  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_label_app]
        target_label: app
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace
    pipeline_stages:
      - json:
          expressions:
            level: level
            request_id: request_id
      - labels:
          level:
          request_id:
```

### Grafana LogQL sorguları

```logql
# Hata logları
{app="api"} | json | level="ERROR"

# Belirli request
{app="api"} | json | request_id="abc-123"

# Yavaş istekler (>500ms)
{app="api"} | json | duration_ms > 500

# Rate
rate({app="api"}[5m])
```

### ELK alternatifi — Filebeat

```yaml
output.elasticsearch:
  hosts: ["https://elasticsearch:9200"]
  index: "api-logs-%{+yyyy.MM.dd}"

filebeat.inputs:
  - type: container
    paths:
      - /var/log/containers/api-*.log
    json.keys_under_root: true
```

### Log retention

```yaml
# Loki limits
limits_config:
  retention_period: 744h  # 31 gün

# Elasticsearch ILM
PUT _ilm/policy/api-logs-policy
{
  "policy": {
    "phases": {
      "hot": { "actions": {} },
      "delete": { "min_age": "30d", "actions": { "delete": {} } }
    }
  }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. slog JSON log + request_id middleware ekleyin.
2. Docker Compose ile Loki + Promtail + Grafana kurun.
3. Grafana'da `{app="api"}` sorgusu ile logları görün.
4. Notları `notlarim/7.10.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Log dosyası container'da | stdout JSON |
| Plain text log | JSON structured |
| PII log (email, şifre) | Redact middleware |
| Correlation ID yok | X-Request-ID zorunlu |
| Retention sınırsız | Disk dolar; ILM/retention policy |

---

## 6. Mini Quiz

**S1:** 12-factor log prensibi nedir?  
**S2:** Loki vs Elasticsearch temel fark?  
**S3:** Correlation ID neden önemli?  
**S4:** LogQL ne işe yarar?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Uygulama log dosyası yönetmez; stdout event stream yazar.  
**C2:** Loki index'lemez, label filtreler — daha ucuz; ES full-text index.  
**C3:** Dağıtık trace'de tek isteği tüm servislerde takip eder.  
**C4:** Loki'de log sorgulama dili; PromQL benzeri.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Loki stack compose + Grafana dashboard: error rate, p99 latency (log'dan), top 10 path. PII redaction helper ekle.

---

## Sonraki Ders

→ [Ders 7.11 — Rate limiting ve DDoS koruması](07-11-rate-limiting-ve-ddos-korumasi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
