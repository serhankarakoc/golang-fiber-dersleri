# Ders 7.8 — Kubernetes Temelleri — Deployment, Service, Ingress

🟡 **Seviye:** Orta–İleri  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 7.2, 7.7

---

## 1. Bu Nedir?

**Kubernetes (K8s)**, container'ları cluster'da orchestrate eden platformdur. Fiber API'nizi production'da çalıştırmak için temel kaynaklar:

| Kaynak | Görev |
|--------|-------|
| **Deployment** | Pod replica, rolling update, image |
| **Service** | Stable network endpoint (ClusterIP/LoadBalancer) |
| **Ingress** | HTTP routing, TLS termination, domain |

```
Internet → Ingress (api.example.com) → Service (api:8080) → Pod'lar (Fiber)
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Horizontal scaling (HPA — Ders 7.9)
- Self-healing (crash → otomatik restart)
- Rolling update (zero-downtime — Ders 7.15)
- Secret/config yönetimi native
- Multi-node cluster'da yük dağıtımı

Docker Compose dev içindir; production'da K8s (veya managed: EKS, GKE, AKS) standarttır.

---

## 3. Nasıl Yapılır?

### Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  labels:
    app: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: ghcr.io/myorg/myapp-api:1.0.0
          ports:
            - containerPort: 8080
              name: http
          envFrom:
            - secretRef:
                name: api-secrets
            - configMapRef:
                name: api-config
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
          startupProbe:
            httpGet:
              path: /health/startup
              port: http
            failureThreshold: 30
            periodSeconds: 2
          livenessProbe:
            httpGet:
              path: /health/live
              port: http
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health/ready
              port: http
            periodSeconds: 5
```

### Service

```yaml
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api
  ports:
    - port: 8080
      targetPort: http
      protocol: TCP
  type: ClusterIP
```

### Ingress (nginx)

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - api.example.com
      secretName: api-tls
  rules:
    - host: api.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  number: 8080
```

### ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  APP_ENV: "production"
  PORT: "8080"
  LOG_LEVEL: "info"
  CORS_ORIGINS: "https://app.example.com"
```

### kubectl komutları

```powershell
kubectl apply -f k8s/
kubectl get pods -l app=api
kubectl logs -f deployment/api
kubectl describe pod <pod-name>
kubectl rollout status deployment/api
kubectl rollout undo deployment/api   # rollback
kubectl port-forward svc/api 8080:8080  # lokal test
```

### Lokal cluster — kind

```powershell
kind create cluster --name dev
kind load docker-image myapp-api:local --name dev
kubectl apply -f k8s/
curl http://localhost:8080/health/live  # port-forward ile
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. kind veya minikube ile lokal cluster kur.
2. Deployment + Service + Ingress apply et.
3. `kubectl rollout restart deployment/api` ile rolling update gözlemle.
4. Notları `notlarim/7.8.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Resource limit yok | OOMKill; requests/limits set et |
| `latest` tag | Immutable version tag (`1.0.0`) |
| Ingress TLS unutma | cert-manager + Let's Encrypt |
| Selector label uyuşmazlığı | Deployment template = Service selector |
| Tek replica prod | min 2 + PDB |

---

## 6. Mini Quiz

**S1:** Deployment ne yönetir?  
**S2:** ClusterIP Service ne sağlar?  
**S3:** Ingress vs LoadBalancer Service farkı?  
**S4:** `maxUnavailable: 0` rolling update'te ne demek?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Pod replica sayısı, image, update stratejisi, probe'lar.  
**C2:** Cluster içi stable DNS/IP; pod'lar değişse endpoint sabit.  
**C3:** Ingress L7 routing + TLS; LB Service genelde L4 ve cloud LB maliyeti.  
**C4:** Update sırasında hiç pod unavailable olmaz; zero-downtime hedefi.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Tam `k8s/` manifest seti: Deployment, Service, Ingress, ConfigMap, Secret template. README'de kind ile deploy adımları.

---

## Sonraki Ders

→ [Ders 7.9 — Horizontal Pod Autoscaler (HPA)](07-09-horizontal-pod-autoscaler-hpa.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
