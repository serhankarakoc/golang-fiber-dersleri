# Ders 8.21 — Performans Benchmark ve Optimizasyon

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.20

---

## 1. Bu Nedir?

**Benchmark**, kodun ne kadar hızlı olduğunu ölçer. **Profiling**, darboğazı bulur.

Go araçları:

| Araç | Kullanım |
|------|----------|
| `testing.B` | Mikro benchmark |
| `pprof` | CPU/memory profil |
| `go test -bench` | Karşılaştırmalı ölçüm |
| `vegeta`/`k6` | HTTP load test |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- NFR-01: p95 < 200ms hedefi
- Premature optimization yerine **ölç → optimize et**
- Connection pool, cache etkinliğini doğrula
- Portfolyo: "Benchmark sonuçları" bölümü

---

## 3. Nasıl Yapılır?

### Go benchmark

```go
// internal/domain/task_test.go
func BenchmarkCanTransitionTo(b *testing.B) {
    for i := 0; i < b.N; i++ {
        domain.StatusTodo.CanTransitionTo(domain.StatusDoing)
    }
}
```

```powershell
go test -bench=. -benchmem ./internal/domain/...
```

### HTTP benchmark (handler)

```go
func BenchmarkTaskList(b *testing.B) {
    app := setupBenchApp()
    req := httptest.NewRequest("GET", "/api/v1/workspaces/"+wsID+"/tasks", nil)
    req.Header.Set("Authorization", "Bearer "+token)

    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        app.Test(req)
    }
}
```

### pprof entegrasyonu

```go
import "github.com/gofiber/fiber/v3/middleware/pprof"

if cfg.App.Env == "development" {
    app.Use(pprof.New())
}
```

```powershell
go tool pprof http://localhost:3000/debug/pprof/profile?seconds=30
```

### Load test (vegeta)

```powershell
echo "GET http://localhost:3000/api/v1/health" | vegeta attack -duration=30s -rate=100 | vegeta report
```

### Optimizasyon checklist

| Alan | Kontrol | Çözüm |
|------|---------|-------|
| DB | N+1 sorgu | JOIN veya batch load |
| DB | Pool tükenmesi | `MaxConns` ayarla |
| JSON | Büyük response | Pagination |
| Auth | Her istekte DB | JWT claim yeterli (rol hariç) |
| Memory | String concat | `strings.Builder` |
| Fiber | `Immutable: false` | `Immutable: true` güvenli ama yavaş; benchmark ile karar |

### pgx pool tuning

```go
config, _ := pgxpool.ParseConfig(databaseURL)
config.MaxConns = 25
config.MinConns = 5
config.MaxConnLifetime = 30 * time.Minute
pool, _ := pgxpool.NewWithConfig(ctx, config)
```

### Sonuç kaydı

`docs/benchmarks.md`:

```markdown
## 2026-06-20 — Lokal Docker

| Endpoint | RPS | p50 | p95 | p99 |
|----------|-----|-----|-----|-----|
| GET /health | 45000 | 0.2ms | 0.5ms | 1ms |
| GET /tasks | 3200 | 8ms | 45ms | 120ms |
| POST /tasks | 1800 | 15ms | 80ms | 200ms |
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `go test -bench` çalıştır; ns/op sonuçlarını kaydet.
2. 1000 task ile list endpoint load test.
3. pprof ile 30s profil al; top 5 CPU fonksiyonu.
4. Cache açık/kapalı benchmark karşılaştır.
5. Connection pool 5 vs 25 karşılaştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Ölçmeden optimize | Önce benchmark baseline |
| `-bench` ile `-race` birlikte | Ayrı çalıştır |
| Lokal sonucu prod sanmak | Prod benzeri load + network |
| Sadece happy path benchmark | Auth + DB dahil gerçekçi |
| pprof production'da açık | Sadece dev/staging veya auth korumalı |

---

## 6. Mini Quiz

**S1:** `b.ResetTimer()` ne zaman çağrılır?

**S2:** p95 metriği ne anlama gelir?

**S3:** N+1 problemi nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Setup maliyetini benchmark dışında bırakmak için döngü öncesi.

**C2:** İsteklerin %95'i bu sürenin altında tamamlanır.

**C3:** Liste için 1 sorgu + her kayıt için 1 sorgu = N+1; JOIN ile çözülür.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

3 endpoint benchmark + vegeta load test + `docs/benchmarks.md` raporu.

Commit: `perf: benchmarks and optimization notes (ders 8.21)`

---

## Sonraki Ders

→ [Ders 8.22 — Kubernetes manifest'leri (bonus)](08-22-kubernetes-manifestleri-bonus.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
