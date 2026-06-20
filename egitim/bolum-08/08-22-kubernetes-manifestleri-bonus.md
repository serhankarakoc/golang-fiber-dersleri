# Ders 8.22 — Kubernetes Manifest'leri (Bonus)

🏆 **Seviye:** Uzman (Bonus)  
**Süre:** ~70 dakika  
**Ön koşul:** Ders 8.20

---

## 1. Bu Nedir?

**Kubernetes (K8s)**, container'ları cluster'da yönetir. TaskFlow için temel manifest'ler:

```
Deployment  → API pod'ları (replica)
Service     → Cluster içi/load balancer erişim
ConfigMap   → Ortam ayarları
Secret      → JWT_SECRET, DB şifresi
Ingress     → Dış dünya HTTPS routing
HPA         → Otomatik ölçekleme
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Production'da Docker Compose yeterli değil
- Zero-downtime deploy (rolling update)
- Otomatik restart ve health check
- Mülakat: "K8s deneyimin var mı?" → manifest göster

---

## 3. Nasıl Yapılır?

### `k8s/deployment.yaml`

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: taskflow-api
  labels:
    app: taskflow
spec:
  replicas: 3
  selector:
    matchLabels:
      app: taskflow
  template:
    metadata:
      labels:
        app: taskflow
    spec:
      containers:
        - name: api
          image: ghcr.io/kullanici/taskflow:latest
          ports:
            - containerPort: 3000
          envFrom:
            - configMapRef:
                name: taskflow-config
            - secretRef:
                name: taskflow-secrets
          livenessProbe:
            httpGet:
              path: /api/v1/health
              port: 3000
            initialDelaySeconds: 10
            periodSeconds: 15
          readinessProbe:
            httpGet:
              path: /api/v1/health
              port: 3000
            initialDelaySeconds: 5
            periodSeconds: 10
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 512Mi
```

### `k8s/service.yaml`

```yaml
apiVersion: v1
kind: Service
metadata:
  name: taskflow-api
spec:
  selector:
    app: taskflow
  ports:
    - port: 80
      targetPort: 3000
  type: ClusterIP
```

### `k8s/configmap.yaml`

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: taskflow-config
data:
  APP_ENV: production
  PORT: "3000"
  CORS_ORIGINS: "https://app.taskflow.com"
  S3_ENDPOINT: "minio.storage.svc:9000"
  S3_BUCKET: taskflow
  S3_USE_SSL: "false"
```

### `k8s/secret.yaml` (örnek — gerçekte sealed-secrets/external-secrets)

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: taskflow-secrets
type: Opaque
stringData:
  DATABASE_URL: postgres://taskflow:PASSWORD@postgres:5432/taskflow?sslmode=disable
  JWT_SECRET: production-secret-min-64-chars-random-generated
  REDIS_URL: redis://redis:6379/0
```

### `k8s/ingress.yaml`

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: taskflow-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
    - hosts: [api.taskflow.com]
      secretName: taskflow-tls
  rules:
    - host: api.taskflow.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: taskflow-api
                port:
                  number: 80
```

### HPA (Horizontal Pod Autoscaler)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: taskflow-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: taskflow-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

### Lokal test: minikube/kind

```powershell
kind create cluster
kubectl apply -f k8s/
kubectl get pods -w
kubectl port-forward svc/taskflow-api 3000:80
```

### SSE + K8s notu

SSE uzun bağlantı gerektirir. Ingress timeout:

```yaml
nginx.ingress.kubernetes.io/proxy-read-timeout: "3600"
```

Çok instance'da SSE için Redis pub/sub (8.13 notu).
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. kind/minikube cluster oluştur.
2. Manifest'leri apply et.
3. `kubectl describe pod` ile probe durumunu gör.
4. Bir pod sil → otomatik yeniden oluşsun.
5. `kubectl rollout restart deployment/taskflow-api` — rolling update.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Secret'ı YAML'a plain commit | Sealed Secrets / External Secrets |
| Probe path yanlış | `/api/v1/health` doğrula |
| Resource limit yok | OOM kill; requests/limits tanımla |
| `:latest` tag production'da | Immutable tag: `v1.2.3` |
| SSE tek pod varsayımı | Sticky session veya Redis pub/sub |

---

## 6. Mini Quiz

**S1:** Liveness vs readiness probe farkı?

**S2:** ConfigMap vs Secret?

**S3:** HPA ne zaman scale eder?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Liveness: pod ölü mü; readiness: trafik almaya hazır mı.

**C2:** ConfigMap düz metin config; Secret hassas veri (base64).

**C3:** CPU/memory hedefinin üzerinde ortalama kullanımda.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`k8s/` klasöründe Deployment, Service, ConfigMap, Secret, Ingress. kind ile lokal deploy screenshot.

Commit: `k8s: Kubernetes manifests (bonus ders 8.22)`

---

## Sonraki Ders

→ [Ders 8.23 — v2 → v3 geçiş senaryosu (bonus)](08-23-v2-v3-gecis-senaryosu-bonus.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
