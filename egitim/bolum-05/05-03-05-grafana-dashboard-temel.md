# Ders 5.3.5 — Grafana dashboard (temel)

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.3.4

---

## 1. Bu Nedir?

**Grafana**, Prometheus (ve diğer kaynaklar) verisini görselleştiren dashboard aracıdır. Panel, query (PromQL) ve alert rule tanımlarsın.

Fiber API health: RPS, p95 latency, error rate tek ekranda.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Sayılar `/metrics` text'inde ham durur — Grafana:

- Trend ve anomaly görsel tespit
- On-call dashboard
- SLO burn rate paneli

---

## 3. Nasıl Yapılır?

### docker-compose snippet

```yaml
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
```

`prometheus.yml`:

```yaml
scrape_configs:
  - job_name: fiber
    static_configs:
      - targets: ["host.docker.internal:3000"]
    metrics_path: /metrics
```

### Örnek PromQL panelleri

| Panel | Query |
|-------|-------|
| RPS | `rate(http_requests_total[1m])` |
| p95 latency | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))` |
| Error % | `sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))` |

Grafana UI: Data source → Prometheus → Dashboard → Panel ekle.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-5 -Force
cd alistirmalar/ders-5-3-5
go mod init ders-5-3-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Grafana dashboard (temel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Scrape target yanlış | host.docker.internal / network |
| PromQL rate window çok kısa | [1m] veya [5m] tutarlı kullan |
| Dashboard paylaşılmıyor | JSON export veya IaC |
| Alert threshold keyfi | SLO tabanlı eşik |

---

## 6. Mini Quiz

**S1:** Grafana veri kaynağı?

**S2:** rate() ne yapar?

**S3:** histogram_quantile ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Prometheus (bu derste)
**C2:** Counter'ın saniye başına artış hızı
**C3:** Yüzdelik latency (p95 vb.)

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

3 panelli Grafana dashboard JSON export + kısa kullanım kılavuzu.

---

## Sonraki Ders

→ [Ders 5.3.6 — Dağıtık izleme (distributed tracing)](05-03-06-dagitik-izleme-distributed-tracing.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
