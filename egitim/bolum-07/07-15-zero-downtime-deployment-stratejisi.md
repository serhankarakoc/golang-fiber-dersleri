# Ders 7.15 — Zero-Downtime Deployment Stratejisi

🔴 **Seviye:** İleri  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 7.7, 7.8, 7.14

---

## 1. Bu Nedir?

**Zero-downtime deployment**, yeni versiyon deploy edilirken kullanıcıların kesinti yaşamamasını hedefler.

```
Eski pod'lar trafik alır
    → Yeni pod'lar başlar (startup probe)
    → Readiness OK → trafik yeni pod'lara
    → Eski pod'lar drain → graceful shutdown
    → Kesinti: 0 saniye
```

Temel bileşenler: **rolling update**, **readiness probe**, **graceful shutdown**, **connection draining**.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Deploy sırasında 502/503 → kullanıcı kaybı
- Sepet terk, ödeme yarım kalma
- SLA ihlali (%99.9 uptime)
- Günde 10 deploy → downtime birikir

Fiber'ın `ShutdownWithContext` + K8s rolling update = zero-downtime temeli.

---

## 3. Nasıl Yapılır?

### Graceful shutdown — Fiber

```go
func runServer(app *fiber.App, cfg *config.Config) {
    quit := make(chan os.Signal, 1)
    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)

    go func() {
        addr := ":" + cfg.Port
        if err := app.Listen(addr); err != nil {
            log.Fatalf("listen: %v", err)
        }
    }()

    <-quit
    log.Println("shutdown başlıyor...")

    ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()

    if err := app.ShutdownWithContext(ctx); err != nil {
        log.Printf("shutdown hatası: %v", err)
    }
    log.Println("shutdown tamamlandı")
}
```

### PreStop hook — connection drain

```yaml
lifecycle:
  preStop:
    exec:
      command: ["/bin/sh", "-c", "sleep 5"]
```

K8s endpoint'ten pod'u çıkarmadan önce 5 saniye bekler; in-flight istekler tamamlanır.

### Rolling update stratejisi

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1        # +1 pod geçici
    maxUnavailable: 0  # hiç pod unavailable olmasın
```

Deploy akışı:

```
Replicas: 3
  → v2 pod başlar (4 total)
  → v2 ready → v1 pod 1 terminate
  → v2 pod 2 başlar
  → ... tüm v1 pod'lar değişir
```

### Readiness gate

```yaml
readinessProbe:
  httpGet:
    path: /health/ready
    port: 8080
  periodSeconds: 3
  failureThreshold: 2
```

Yeni pod ready olmadan trafik almaz.

### Database migration stratejisi

```
Backward-compatible migration:
  1. Deploy v2 (yeni kolon ekler, eski kod okur)
  2. Deploy v3 (yeni kolonu kullanır)
  3. Deploy v4 (eski kolonu siler)

Asla: deploy + breaking migration aynı anda
```

```go
// Expand-contract pattern
// v1: SELECT id, name FROM users
// v2: ALTER ADD email; SELECT id, name, email (email nullable)
// v3: email NOT NULL constraint
```

### Blue-Green (alternatif)

```
Blue (v1)  ← trafik
Green (v2) ← deploy + test
Switch ingress → Green
Blue standby (rollback hazır)
```

```yaml
# İki Deployment, tek Service selector switch
kubectl patch service api -p '{"spec":{"selector":{"version":"green"}}}'
```

### Canary deployment

```yaml
# Argo Rollouts veya Flagger
steps:
  - setWeight: 10    # %10 trafik yeni versiyona
  - pause: {duration: 5m}
  - setWeight: 50
  - pause: {duration: 5m}
  - setWeight: 100
```

Hata metrikleri (5xx rate) artarsa otomatik rollback.

### CI/CD pipeline entegrasyonu

```yaml
# .github/workflows/deploy.yml
- name: Deploy
  run: |
    kubectl set image deployment/api api=ghcr.io/org/myapp:${{ github.sha }}
    kubectl rollout status deployment/api --timeout=5m

- name: Rollback on failure
  if: failure()
  run: kubectl rollout undo deployment/api
```

### Load test deploy sırasında

```powershell
# Sürekli istek — deploy sırasında 0 hata hedefi
while ($true) {
    try {
        $r = Invoke-WebRequest -Uri "https://api.example.com/health/live" -UseBasicParsing
        if ($r.StatusCode -ne 200) { Write-Host "FAIL: $($r.StatusCode)" }
    } catch { Write-Host "ERROR: $_" }
    Start-Sleep -Milliseconds 100
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Rolling update deploy yap; eşzamanlı health check loop çalıştır.
2. `maxUnavailable: 0` ile sıfır 502 hedefle.
3. Graceful shutdown timeout'unu 5 saniyeye düşür; in-flight istek davranışını gözlemle.
4. Notları `notlarim/7.15.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| SIGTERM ignore | Shutdown handler |
| Readiness = liveness | Ayrı endpoint |
| Breaking DB migration + deploy | Expand-contract |
| preStop yok | 5–15s sleep |
| Rollback planı yok | `kubectl rollout undo` test et |

---

## 6. Mini Quiz

**S1:** Zero-downtime için hangi 3 mekanizma şart?  
**S2:** preStop hook neden sleep yapar?  
**S3:** maxUnavailable: 0 ne garanti eder?  
**S4:** Canary vs blue-green farkı?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Rolling update, readiness probe, graceful shutdown.  
**C2:** Endpoint'ten çıkarılma ile SIGTERM arasında in-flight istek süresi tanır.  
**C3:** Update boyunca minimum replica sayısı korunur; kapasite düşmez.  
**C4:** Canary kademeli trafik shift; blue-green anlık tam geçiş.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Zero-downtime deploy script + migration expand-contract dokümantasyonu. Deploy sırasında 5 dk continuous health check — 0 failure kanıtı.

---

## Sonraki Ders

→ [Ders 7.16 — Backup ve disaster recovery (temel)](07-16-backup-ve-disaster-recovery-temel.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
