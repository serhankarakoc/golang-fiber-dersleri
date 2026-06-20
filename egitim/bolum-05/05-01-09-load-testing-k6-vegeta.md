# Ders 5.1.9 — Load testing: `k6`, `vegeta`

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.1.8

---

## 1. Bu Nedir?

**Load testing**, sistemin hedef yük altındaki davranışını ölçer: RPS, latency dağılımı (p50/p95/p99), hata oranı. **k6** (JavaScript senaryoları) ve **vegeta** (CLI HTTP hammer) yaygın araçlardır.

Benchmark tek fonksiyon ölçer; load test **tüm stack**'i (network, OS, Fiber, DB) ölçer.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Production'a çıkmadan önce:

- Kapasite planlama (kaç pod yeterli?)
- Regresyon: deploy sonrası p99 şişti mi?
- Breaking point: sistem nerede kırılıyor?

Fiber'ın yüksek throughput iddiasını load test doğrular.

---

## 3. Nasıl Yapılır?

### vegeta ile hızlı test

```bash
echo "GET http://localhost:3000/health" | vegeta attack -duration=30s -rate=1000 | vegeta report
echo "GET http://localhost:3000/api/users" | vegeta attack -duration=60s -rate=500 -workers=50 | vegeta plot > plot.html
```

### k6 senaryosu

`load.js`:

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 100 },
    { duration: '1m', target: 500 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<200'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const res = http.get('http://localhost:3000/api/items');
  check(res, { 'status 200': (r) => r.status === 200 });
  sleep(0.1);
}
```

```bash
k6 run load.js
```

### Fiber test hedefi

```go
app.Get("/api/items", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"items": []int{1, 2, 3}})
})
```

| Metrik | Hedef (örnek) |
|--------|---------------|
| p95 latency | < 200 ms |
| Error rate | < %1 |
| RPS | SLA'ya göre |
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. Health endpoint'e vegeta ile 30s / 1000 RPS testi çalıştır.
2. k6 stages ile ramp-up/down dene; p95 grafiğini kaydet.
3. Prefork açık/kapalı aynı testi tekrarla — tablo karşılaştır.
4. p99 şişmesi görürsen pprof al (5.1.2).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Lokalde prod ayarları test etmemek | Prod-like config ile test |
| Sadece ortalama latency bakmak | p95/p99 tail latency kritik |
| DB/mock olmadan yanlış hedef | Gerçekçi downstream simülasyonu |
| Warm-up olmadan ölçüm | İlk saniyeleri rapordan çıkar |

---

## 6. Mini Quiz

**S1:** vegeta ne üretir?

**S2:** k6 thresholds ne işe yarar?

**S3:** Load test vs benchmark?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** HTTP attack + latency/throughput raporu
**C2:** Test geçti/kaldı kriteri (SLO)
**C3:** Load test tüm sistem; benchmark tek kod parçası

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

k6 ile 3 aşamalı senaryo yaz; prefork on/off RPS ve p95 tablosu + 1 paragraf yorum ekle.

---

## Sonraki Ders

→ [Ders 5.1.10 — Go 1.26 SIMD — vektör işlemleri (deneysel)](05-01-10-go-126-simd-vektor-islemleri-deneysel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
