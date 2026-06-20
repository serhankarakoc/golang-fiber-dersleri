# Ders 7.14 — `GOMAXPROCS`, Resource Limit, ulimit

🟡 **Seviye:** Orta–İleri  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 7.8, 7.9

---

## 1. Bu Nedir?

Container ve Kubernetes ortamında Go runtime'ın gördüğü CPU sayısı ile **gerçek CPU limiti** farklı olabilir. Bu uyumsuzluk performans sorunlarına yol açar.

| Kavram | Açıklama |
|--------|----------|
| **GOMAXPROCS** | Eşzamanlı OS thread sayısı (Go scheduler) |
| **CPU limit** | K8s `resources.limits.cpu` — cgroup quota |
| **ulimit** | Process başına max open file, memory |

```
K8s: cpu limit 500m (0.5 core)
Go varsayılan: GOMAXPROCS = node CPU (16)
Sonuç: 16 thread 0.5 core'da → throttle → yüksek latency
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Throttling → P99 latency spike
- OOMKill → pod restart döngüsü
- "Too many open files" → connection refused
- HPA scale out ama her pod verimsiz

Go 1.26 container-aware scheduling ile iyileşti; yine de explicit yapılandırma önerilir.

---

## 3. Nasıl Yapılır?

### automaxprocs (Uber)

```powershell
go get go.uber.org/automaxprocs
```

```go
// cmd/api/main.go
import _ "go.uber.org/automaxprocs"

func main() {
    // init() otomatik GOMAXPROCS = cgroup CPU quota
    log.Printf("GOMAXPROCS: %d", runtime.GOMAXPROCS(0))
    // ...
}
```

### Manuel GOMAXPROCS

```go
func init() {
    if v := os.Getenv("GOMAXPROCS"); v != "" {
        if n, err := strconv.Atoi(v); err == nil && n > 0 {
            runtime.GOMAXPROCS(n)
        }
    }
}
```

### Kubernetes resource tanımı

```yaml
resources:
  requests:
    cpu: "250m"
    memory: "256Mi"
  limits:
    cpu: "1000m"      # 1 full core
    memory: "512Mi"
```

**Kural:** requests ≈ normal yük; limits ≈ burst ceiling. CPU request olmadan HPA çalışmaz (Ders 7.9).

### Memory limit ve Go GC

```go
// GOMEMLIMIT (Go 1.19+) — soft memory limit
// Kubernetes memory limit'in ~90'ı
func init() {
    if v := os.Getenv("GOMEMLIMIT"); v != "" {
        debug.SetMemoryLimit(parseBytes(v))
    }
}
```

```yaml
env:
  - name: GOMEMLIMIT
    value: "460MiB"   # 512Mi limit'in %90'ı
  - name: GOGC
    value: "100"      # default; memory pressure'da düşürülebilir
```

### ulimit — open files

Fiber yüksek concurrency'de çok socket açar:

```dockerfile
# Dockerfile (Alpine — distroless'ta farklı)
# docker-compose:
services:
  api:
    ulimits:
      nofile:
        soft: 65536
        hard: 65536
```

Kubernetes:

```yaml
securityContext:
  # Privileged olmadan limits.yaml gerekir
containers:
  - name: api
    # ...
initContainers:
  - name: increase-fd-ulimit
    image: busybox
    command: ["sh", "-c", "ulimit -n 65536"]
    securityContext:
      privileged: true
```

Pratik çözüm: node seviyesinde yeterli `fs.file-max` + makul `Concurrency` limit.

### Fiber Concurrency ayarı

```go
app := fiber.New(fiber.Config{
    Concurrency: 256 * 1024, // default; memory'e göre ayarla
    ReadBufferSize:  4096,
    WriteBufferSize: 4096,
})
```

### Prefork dikkat

```go
// EnablePrefork: her pod N process
// GOMAXPROCS × prefork_workers = toplam thread baskısı
app := fiber.New(fiber.Config{
    EnablePrefork: cfg.Env == "production" && cfg.PreforkEnabled,
})
```

K8s'te genelde prefork **kapalı**, HPA ile pod scale tercih edilir.

### Monitoring

```go
// Prometheus metrikleri
go_goroutines
go_threads
process_cpu_seconds_total
container_cpu_cfs_throttled_seconds_total  // throttle göstergesi!
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `automaxprocs` ekleyin; startup log'da GOMAXPROCS değerini görün.
2. K8s'te CPU limit 200m ile throttle simüle edin; `kubectl top` + latency karşılaştırın.
3. `GOMEMLIMIT` set edin; memory stress testinde OOMKill yerine GC artışını gözlemleyin.
4. Notları `notlarim/7.14.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Resource limit tanımsız | requests + limits set |
| GOMAXPROCS = node CPU | automaxprocs |
| Memory limit = Go heap sanmak | GOMEMLIMIT + overhead payı |
| ulimit default 1024 | 65536 veya Concurrency düşür |
| Prefork + HPA + yüksek GOMAXPROCS | Prefork kapat, pod scale |

---

## 6. Mini Quiz

**S1:** GOMAXPROCS ne kontrol eder?  
**S2:** CPU throttling belirtisi nedir?  
**S3:** GOMEMLIMIT ne yapar?  
**S4:** K8s'te neden prefork yerine HPA?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go runtime'ın eşzamanlı OS thread sayısı.  
**C2:** `container_cpu_cfs_throttled_seconds` artışı; yüksek latency under load.  
**C3:** Soft heap limit; GC'yi agresifleştirerek OOMKill riskini azaltır.  
**C4:** Pod horizontal scale daha esnek; prefork pod içi scale HPA ile çakışır.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Deployment'a resource requests/limits + automaxprocs + GOMEMLIMIT. Load test öncesi/sonrası P99 latency tablosu. Throttle metrik dashboard'u.

---

## Sonraki Ders

→ [Ders 7.15 — Zero-downtime deployment stratejisi](07-15-zero-downtime-deployment-stratejisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
