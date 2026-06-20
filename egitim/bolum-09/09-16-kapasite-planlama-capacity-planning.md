# Ders 9.16 — Kapasite Planlama (Capacity Planning)

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 9.14

---

## 1. Bu Nedir?

**Kapasite planlama**, gelecek yükü tahmin edip altyapıyı önceden boyutlandırmaktır.

```
Mevcut: 1000 DAU, 50 RPS peak
6 ay sonra: 10000 DAU, 500 RPS peak → ne kadar CPU/RAM/DB connection?
```
Günlük hayat analojisi:

> Restoran **menüsü ve sipariş sistemi** gibidir: her yemek (kaynak) belirli kodla (`/tasks`) sipariş edilir; garson tutarlı cevap verir (HTTP status + JSON envelope). Menü değişince versiyon numarası (`/v1`) güncellenir.


---

## 2. Neden Lazım?

- Black Friday / lansman spike
- Maliyet optimizasyonu (aşırı provizyon pahalı)
- SLA ihlali önleme
- TaskFlow SaaS büyüme senaryosu

---

## 3. Nasıl Yapılır?

### Temel formül

```
Gerekli instance = (Peak RPS × p95 latency) / (Instance başına RPS)
```

Örnek:
- Peak 500 RPS
- Her Fiber instance ~2000 RPS (GET /health benchmark)
- Güvenlik marjı %50 → 500 / 2000 × 1.5 ≈ 1 instance (API hafif)
- Ağır endpoint (POST /tasks): 200 RPS/instance → 500/200×1.5 ≈ 4 instance

### Kaynak tablosu (TaskFlow tahmini)

| Bileşen | 100 DAU | 10K DAU | 100K DAU |
|---------|---------|---------|----------|
| API pod | 1 | 3–5 | 15–30 |
| PostgreSQL | 1 small | 1 medium + replica | Cluster |
| Redis | 1 small | 1 medium | Cluster |
| MinIO | 1 | 3 (distributed) | S3 managed |

### DB connection pool

```
Max connections = (API instance sayısı × pool per instance)
PostgreSQL max_connections > toplam pool + admin
```

Örnek: 5 API × 25 pool = 125; PG `max_connections=200`

### Load test ile doğrulama

```powershell
vegeta attack -duration=300s -rate=500 -targets=targets.txt | vegeta report
```

Metrikler: CPU %, memory, DB connections, error rate.

### Autoscaling (K8s HPA)

```yaml
minReplicas: 2
maxReplicas: 20
targetCPUUtilization: 70
```

### Planlama döngüsü

1. Mevcut metrik topla (4 hafta)
2. Büyüme oranı tahmin et (%10/ay)
3. Load test ile tavan bul
4. 3–6 ay horizon ile kaynak planla
5. Çeyrekte gözden geçir
### Üretim ipuçları

- Tutarlı hata envelope: `{success, error: {code, message}}`.
- Pagination'da cursor tercih et; büyük offset'ler DB'yi yorar.
- Breaking change → yeni API versiyonu; eskiyi deprecation header ile bildir.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-16 -Force
cd alistirmalar/ders-9-16
go mod init ders-9-16
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Kapasite Planlama (Capacity Planning)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sadece CPU'ya bakmak | DB, network, disk I/O |
| Peak değil average | Peak + marj planla |
| Connection pool sınırsız | PG limit aşma |
| Autoscaling gecikmesi | Min replica yeterli tut |
| Test verisi ≠ prod pattern | Prod benzeri senaryo |

---

## 6. Mini Quiz

**S1:** 5 API instance × 25 pool = ?

**S2:** HPA neden min replica ister?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** 125 PostgreSQL bağlantısı (API tarafı).

**C2:** Scale-up 30–60s sürer; ani spike'ta min kapasite gerekli.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

`docs/capacity-plan.md` — 3 büyüme senaryosu + kaynak tablosu + load test sonucu.

---

## Sonraki Ders

→ [Ders 9.17 — İleri düzey debugging (race, deadlock, memory leak)](09-17-ileri-duzey-debugging-race-deadlock-memory-leak.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
