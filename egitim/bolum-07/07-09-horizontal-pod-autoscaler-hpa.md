# Ders 7.9 — Horizontal Pod Autoscaler (HPA)

🟡 **Seviye:** İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 7.8

---

## 1. Bu Nedir?

**HPA (Horizontal Pod Autoscaler)**, metrik eşiğine göre pod replica sayısını otomatik artırır/azaltır:

```
CPU > %70  →  3 pod  →  5 pod  →  8 pod
CPU < %30  →  8 pod  →  5 pod  →  3 pod (cooldown sonrası)
```

Vertical scaling (daha büyük makine) yerine **yatay scaling** (daha çok pod) — 12-factor VIII (Concurrency).
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

- Black Friday trafiği → otomatik scale out
- Gece düşük trafik → scale in, maliyet tasarrufu
- Manuel `kubectl scale` yavaş ve reaktif
- Fiber stateless → HPA için ideal

---

## 3. Nasıl Yapılır?

### Ön koşul — metrics-server

```powershell
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl top pods
```

### CPU tabanlı HPA

```yaml
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
        - type: Percent
          value: 100
          periodSeconds: 60
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Percent
          value: 10
          periodSeconds: 60
```

### Custom metric — Prometheus Adapter

Fiber Prometheus endpoint'inizden (Bölüm 5) RPS metriği:

```yaml
metrics:
  - type: Pods
    pods:
      metric:
        name: http_requests_per_second
      target:
        type: AverageValue
        averageValue: "1000"
```

Prometheus'tan metrik export:

```go
// Bölüm 5'teki prometheus middleware
httpRequestsTotal.Inc()
```

### Deployment resource requests (zorunlu)

HPA CPU utilization için requests gerekli:

```yaml
resources:
  requests:
    cpu: "100m"
    memory: "128Mi"
  limits:
    cpu: "500m"
    memory: "512Mi"
```

Requests olmadan HPA çalışmaz.

### Load test ile HPA doğrulama

```powershell
# k6 load test
k6 run --vus 100 --duration 5m scripts/load.js

# Başka terminal
kubectl get hpa api-hpa -w
kubectl get pods -l app=api -w
```

```javascript
// scripts/load.js
import http from 'k6/http';
export default function () {
  http.get('https://api.example.com/api/v1/products');
}
```

### Fiber prefork + HPA

Prefork (`EnablePrefork`) pod başına çok process açar. HPA pod sayısını scale eder — ikisi birlikte dikkatli kullanın:

```
Toplam process = pod_sayısı × prefork_workers
GOMAXPROCS ayarı (Ders 7.14) ile birlikte planlayın
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-7-9 -Force
cd alistirmalar/ders-7-9
go mod init ders-7-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Horizontal Pod Autoscaler (HPA)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Resource requests yok | Deployment'a requests ekle |
| minReplicas: 1 prod | min 2 (HA) |
| Scale down çok agresif | stabilizationWindowSeconds artır |
| Stateful app HPA | Stateless'e geç veya KEDA |
| Cold start yavaş | Startup probe + minReplicas yeterli |

---

## 6. Mini Quiz

**S1:** HPA neye göre scale eder?  
**S2:** `minReplicas` prod'da neden ≥2?  
**S3:** metrics-server ne sağlar?  
**S4:** Scale down stabilization window neden uzun?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** CPU/memory utilization veya custom metrik (RPS, queue depth).  
**C2:** Tek pod crash = outage; HA için minimum 2.  
**C3:** Pod/node kaynak kullanım metrikleri; `kubectl top` ve HPA için gerekli.  
**C4:** Trafik dalgalanmasında gereksiz scale down/up flapping önlenir.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** HPA YAML + k6 load test script. Grafana'da pod count vs RPS grafiği (Bölüm 5 entegrasyonu). README'de scale davranışı dokümante et.

---

## Sonraki Ders

→ [Ders 7.10 — Log rotasyonu ve merkezi log (Loki/ELK)](07-10-log-rotasyonu-ve-merkezi-log-loki-elk.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
