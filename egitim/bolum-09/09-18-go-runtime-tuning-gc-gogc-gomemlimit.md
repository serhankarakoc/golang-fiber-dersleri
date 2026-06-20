# Ders 9.18 — Go Runtime Tuning (GC, GOGC, GOMEMLIMIT)

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 8.21

---

## 1. Bu Nedir?

Go **otomatik garbage collector (GC)** ile belleği yönetir. Runtime tuning ile GC davranışını kontrol edersin.

| Değişken | Varsayılan | Etki |
|----------|------------|------|
| `GOGC` | 100 | Heap büyüme eşiği (%); düşük = sık GC |
| `GOMEMLIMIT` | sınırsız | Soft memory limit (Go 1.19+) |
| `GOMAXPROCS` | CPU sayısı | Paralel goroutine limiti |
Günlük hayat analojisi:

> Restoran **menüsü ve sipariş sistemi** gibidir: her yemek (kaynak) belirli kodla (`/tasks`) sipariş edilir; garson tutarlı cevap verir (HTTP status + JSON envelope). Menü değişince versiyon numarası (`/v1`) güncellenir.


---

## 2. Neden Lazım?

- Yüksek RPS'te GC pause latency spike
- Container memory limit aşımı OOMKill
- TaskFlow 512Mi limit K8s'te optimize etme

---

## 3. Nasıl Yapılır?

### GOGC

```
GOGC=100 → heap 2x büyüyünce GC çalışır
GOGC=50  → daha sık GC, daha az RAM
GOGC=200 → daha seyrek GC, daha fazla RAM
GOGC=off → GC kapalı (sadece test!)
```

```powershell
$env:GOGC=50; go run ./cmd/api
```

### GOMEMLIMIT

```powershell
# Container 512Mi ise
$env:GOMEMLIMIT="450MiB"
```

Soft limit: GC agresifleşir; hard OOM önlenir.

### GC metrikleri

```go
import "runtime/metrics"

func printGCStats() {
    var samples []metrics.Sample
    samples = append(samples, metrics.Sample{Name: "/gc/heap/live:bytes"})
    metrics.Read(samples)
    log.Printf("heap live: %d", samples[0].Value.Uint64())
}
```

veya `GODEBUG=gctrace=1`:

```
gc 1 @0.012s 2%: 0.018+0.45+0.003 ms clock, 0.14+0.38/0.90/0.0+0.0 ms cpu
```

### Fiber + GC ipuçları

- Büyük JSON response → allocation; pagination kullan
- `sync.Pool` sık allocate edilen buffer'lar için
- String concatenation yerine `strings.Builder`

```go
var bufferPool = sync.Pool{
    New: func() any { return new(bytes.Buffer) },
}
```

### K8s resource + GOMEMLIMIT

```yaml
resources:
  limits:
    memory: 512Mi
env:
  - name: GOMEMLIMIT
    value: "460MiB"  # ~%90 of limit
```

### Ne zaman tune et?

| Tune et | Tune etme |
|---------|-----------|
| OOMKill görüyorsan | Premature (ölçmeden) |
| p99 GC pause yüksek | Küçük API, düşük trafik |
| Container limit sıkı | Lokal dev |
### Üretim ipuçları

- Tutarlı hata envelope: `{success, error: {code, message}}`.
- Pagination'da cursor tercih et; büyük offset'ler DB'yi yorar.
- Breaking change → yeni API versiyonu; eskiyi deprecation header ile bildir.


---

## 4. Dene

1. `GODEBUG=gctrace=1` ile 1000 istek; GC sıklığını gözlemle.
2. GOGC=50 vs 200 benchmark karşılaştır.
3. GOMEMLIMIT=100MiB ile yük testi; OOM yerine GC throttle.
4. `sync.Pool` ile JSON buffer; allocation azalması.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| GOGC=off production | Memory leak birikir |
| GOMEMLIMIT > container limit | OOMKill |
| Her projede aynı GOGC | Workload'a göre ölç |
| sync.Pool her yerde | Sadece hot path, sık allocate |
| GC'yi suçlama önce | Allocation profil önce |

---

## 6. Mini Quiz

**S1:** GOGC=50 ne yapar?

**S2:** GOMEMLIMIT hard mı soft mu?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Daha sık GC; daha az bellek, biraz daha CPU.

**C2:** Soft limit; GC baskısı artar, garantili kesme değil.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

GC tuning deneyi: 3 GOGC değeri + benchmark tablosu + K8s env önerisi.

---

## Sonraki Ders

→ [Ders 9.19 — Fiber kaynak kodunu okuma rehberi](09-19-fiber-kaynak-kodunu-okuma-rehberi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
