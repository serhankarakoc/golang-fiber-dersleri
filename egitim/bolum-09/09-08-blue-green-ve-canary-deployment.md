# Ders 9.8 — Blue-Green ve Canary Deployment

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.19–8.22

---

## 1. Bu Nedir?

**Blue-green:** İki identik ortam; trafik anında birinden diğerine kayar.

```
        ┌─ Blue (v1.0)  ← %100 trafik
LB ─────┤
        └─ Green (v1.1) ← deploy + test, sonra switch
```

**Canary:** Yeni versiyona kademeli trafik.

```
v1.0 ← %90 trafik
v1.1 ← %10 trafik  → metrik OK → %50 → %100
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Zero-downtime deploy
- Hızlı rollback (blue'ya geri dön)
- Canary ile riski sınırlı test
- TaskFlow production güncellemesi kesintisiz

---

## 3. Nasıl Yapılır?

### Docker Compose blue-green

```yaml
# docker-compose.green.yml
services:
  api-green:
    image: taskflow:v1.1
    labels:
      - "traefik.http.routers.api.rule=Host(`api.local`)"
```

Traefik/Nginx upstream switch:

```nginx
upstream taskflow {
    server api-blue:3000 weight=100;
    server api-green:3000 weight=0;  # canary: weight=10
}
```

### Kubernetes rolling update (varsayılan)

```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

### K8s canary (Ingress NGINX)

```yaml
# v1 stable
# v2 canary — annotation
nginx.ingress.kubernetes.io/canary: "true"
nginx.ingress.kubernetes.io/canary-weight: "10"
```

### Argo Rollouts

```yaml
strategy:
  canary:
    steps:
      - setWeight: 10
      - pause: {duration: 5m}
      - setWeight: 50
      - pause: {duration: 5m}
      - setWeight: 100
```

### Rollback kriterleri

| Metrik | Eşik | Aksiyon |
|--------|------|---------|
| Error rate | > %1 | Rollback |
| p95 latency | > 500ms | Rollback |
| Health check fail | 3 ardışık | Rollback |

### Database migration + deploy

```
1. Backward-compatible migration (yeni kolon nullable)
2. Deploy yeni kod (eski + yeni kolon okur)
3. Veri migrate
4. Eski kolon kaldır (ayrı release)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-8 -Force
cd alistirmalar/ders-9-8
go mod init ders-9-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Blue-Green ve Canary Deployment** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Breaking DB migration + deploy | Expand-contract pattern |
| Canary metrik izlememek | Prometheus alert + otomatik rollback |
| Session sticky sorunu | Stateless JWT veya shared session |
| İki versiyon uzun süre paralel | Canary süresini sınırla |
| Green'e trafik switch test etmeden | Smoke test green'de önce |

---

## 6. Mini Quiz

**S1:** Blue-green vs canary fark?

**S2:** Expand-contract pattern nedir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Blue-green anında switch; canary kademeli trafik artışı.

**C2:** Önce genişlet (yeni şema), sonra migrate, sonra daralt (eski sil).

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Deploy runbook: blue-green veya canary adımları + rollback prosedürü.

---

## Sonraki Ders

→ [Ders 9.9 — Chaos engineering temelleri](09-09-chaos-engineering-temelleri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
