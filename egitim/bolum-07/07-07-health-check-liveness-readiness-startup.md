# Ders 7.7 — Health Check — Liveness, Readiness, Startup

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 7.4

---

## 1. Bu Nedir?

Kubernetes ve orchestrator'lar pod'un sağlığını üç probe ile izler:

| Probe | Soru | Fail olursa |
|-------|------|-------------|
| **Startup** | Uygulama ayağa kalktı mı? | Pod restart (yavaş başlangıç) |
| **Liveness** | Process deadlock'ta mı? | Pod restart |
| **Readiness** | Trafik alabilir mi? | Service'ten çıkar (restart yok) |

```
                    ┌─────────────┐
  Load Balancer ──► │ Ready pods  │ ◄── readiness OK
                    └─────────────┘
                           │
              readiness FAIL → trafik kesilir, pod ayakta kalır
              liveness FAIL  → pod öldürülür, yenisi başlar
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- DB bağlantısı kopuk pod'a istek gitmesin (readiness)
- Deadlock'ta pod sonsuza kadar takılı kalmasın (liveness)
- 30 saniye boot süren app erken kill edilmesin (startup)
- Zero-downtime deploy (Ders 7.15) readiness'e dayanır

---

## 3. Nasıl Yapılır?

### Fiber health endpoint'leri

```go
// internal/handler/health_handler.go
package handler

type HealthHandler struct {
    db    *sql.DB
    redis *redis.Client
}

func (h *HealthHandler) Liveness(c fiber.Ctx) error {
    // Sadece process ayakta mı — hafif, dependency yok
    return c.JSON(fiber.Map{
        "status": "alive",
        "uptime": time.Since(startTime).String(),
    })
}

func (h *HealthHandler) Readiness(c fiber.Ctx) error {
    ctx, cancel := context.WithTimeout(c.Context(), 2*time.Second)
    defer cancel()

    if err := h.db.PingContext(ctx); err != nil {
        return c.Status(fiber.StatusServiceUnavailable).JSON(fiber.Map{
            "status": "not ready",
            "reason": "database",
        })
    }

    if err := h.redis.Ping(ctx).Err(); err != nil {
        return c.Status(fiber.StatusServiceUnavailable).JSON(fiber.Map{
            "status": "not ready",
            "reason": "redis",
        })
    }

    return c.JSON(fiber.Map{"status": "ready"})
}

func (h *HealthHandler) Startup(c fiber.Ctx) error {
    // Migration tamamlandı mı, cache warmed mı?
    if !migrationsDone.Load() {
        return c.Status(fiber.StatusServiceUnavailable).JSON(fiber.Map{
            "status": "starting",
        })
    }
    return c.SendStatus(fiber.StatusOK)
}
```

### Route kaydı

```go
health := handler.NewHealthHandler(db, redis)
app.Get("/health/live", health.Liveness)
app.Get("/health/ready", health.Readiness)
app.Get("/health/startup", health.Startup)
```

### Kubernetes probe tanımı

```yaml
apiVersion: apps/v1
kind: Deployment
spec:
  template:
    spec:
      containers:
        - name: api
          image: myapp-api:latest
          ports:
            - containerPort: 8080

          startupProbe:
            httpGet:
              path: /health/startup
              port: 8080
            failureThreshold: 30
            periodSeconds: 2

          livenessProbe:
            httpGet:
              path: /health/live
              port: 8080
            initialDelaySeconds: 0
            periodSeconds: 10
            timeoutSeconds: 3
            failureThreshold: 3

          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8080
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 2
```

### Docker Compose healthcheck

```yaml
api:
  healthcheck:
    test: ["CMD", "wget", "-qO-", "http://localhost:8080/health/ready"]
    interval: 10s
    timeout: 3s
    retries: 3
    start_period: 15s
```

### Graceful degradation

Readiness fail ederken liveness geçmeli — DB geçici kopuklukta pod restart değil, trafik kesilir:

```go
// Liveness: asla DB ping etme
// Readiness: DB ping et
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Üç health endpoint'i implement edin.
2. DB'yi durdurun; readiness 503, liveness 200 doğrulayın.
3. Kubernetes manifest'e probe ekleyin (minikube/kind).
4. Notları `notlarim/7.7.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Tek `/health` hepsi için | Ayrı live/ready/startup |
| Liveness'te DB ping | Sadece readiness'te |
| Probe timeout çok kısa | DB latency + 2s buffer |
| Startup probe yok | Yavaş boot → liveness kill |
| Health endpoint auth arkasında | Probe erişemez — muaf tut |

---

## 6. Mini Quiz

**S1:** Readiness fail olunca pod restart olur mu?  
**S2:** Liveness ne zaman restart tetikler?  
**S3:** Startup probe neden gerekli?  
**S4:** Health endpoint neden auth'sız olmalı?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; Service endpoint listesinden çıkar, trafik kesilir.  
**C2:** Process yanıt vermiyor/deadlock — kubelet pod'u öldürür.  
**C3:** Uzun boot süresinde liveness erken kill etmesin diye.  
**C4:** K8s/Docker probe'ları token taşımaz; 401 alırsa sürekli fail.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Health handler + K8s Deployment YAML. DB down simülasyonu: readiness 503 30 saniye, recovery sonrası otomatik ready.

---

## Sonraki Ders

→ [Ders 7.8 — Kubernetes temelleri — Deployment, Service, Ingress](07-08-kubernetes-temelleri-deployment-service-ingress.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
