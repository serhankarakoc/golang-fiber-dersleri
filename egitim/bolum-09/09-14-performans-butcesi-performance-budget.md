# Ders 9.14 — Performans Bütçesi (Performance Budget)

🏆 **Seviye:** Uzman  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 8.21

---

## 1. Bu Nedir?

**Performance budget**, endpoint veya sayfa için kabul edilebilir performans sınırlarıdır.

TaskFlow NFR-01:

| Endpoint | p50 | p95 | p99 | Max RPS |
|----------|-----|-----|-----|---------|
| GET /health | 1ms | 5ms | 10ms | 50000 |
| GET /tasks | 10ms | 100ms | 200ms | 5000 |
| POST /tasks | 20ms | 150ms | 300ms | 2000 |
| POST /auth/login | 50ms | 200ms | 500ms | 500 |

Bütçe aşılırsa: PR merge bloklanır veya aksiyon planı gerekir.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- "Yavaşladı ama ne zaman?" sorusuna cevap
- Regresyon erken yakalanır (CI benchmark)
- Ürün ve mühendislik ortak SLA
- Kullanıcı deneyimi ölçülebilir

---

## 3. Nasıl Yapılır?

### Benchmark CI gate

```yaml
- name: Benchmark regression
  run: |
    go test -bench=. -benchmem ./internal/... > new.txt
    benchstat baseline.txt new.txt
    # %10'dan fazla regresyon → fail
```

### vegeta budget test

```powershell
echo "GET http://localhost:3000/api/v1/workspaces/$WS/tasks" |
  vegeta attack -duration=60s -rate=100 -header="Authorization: Bearer $TOKEN" |
  vegeta report -type=p95
```

### Prometheus alert

```yaml
- alert: TaskListP95High
  expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{path="/tasks"}[5m])) > 0.2
  for: 5m
```

### Fiber middleware timing

```go
app.Use(func(c fiber.Ctx) error {
    start := time.Now()
    err := c.Next()
    duration := time.Since(start)
    metrics.Observe(c.Path(), c.Method(), c.Response().StatusCode(), duration)
    return err
})
```

### Bütçe ihlali aksiyon planı

1. Profil al (pprof)
2. N+1, cache miss, pool tükenmesi kontrol
3. Fix + benchmark tekrar
4. Bütçeyi güncelle (gerekirse ADR)
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-14 -Force
cd alistirmalar/ders-9-14
go mod init ders-9-14
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Performans Bütçesi (Performance Budget)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Bütçe yok, hisse karar | Sayısal threshold |
| Sadece lokal ölçüm | Staging/prod benzeri ortam |
| p50'ye bakıp p99 görmezden | Tail latency kullanıcıyı etkiler |
| Bütçe güncellenmez | Çeyrekte gözden geçir |
| Her endpoint aynı bütçe | Kritiklik ve kullanıma göre ayarla |

---

## 6. Mini Quiz

**S1:** p95 neden p50'den önemli bazen?

**S2:** Performance budget CI'da nasıl enforce edilir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** %5 kullanıcı kötü deneyim yaşar; outlier'lar görünür.

**C2:** Benchmark regression gate; benchstat karşılaştırma.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Performance budget dokümanı + 1 endpoint vegeta raporu + CI benchmark adımı taslağı.

---

## Sonraki Ders

→ [Ders 9.15 — Güvenlik denetimi (security audit checklist)](09-15-guvenlik-denetimi-security-audit-checklist.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
