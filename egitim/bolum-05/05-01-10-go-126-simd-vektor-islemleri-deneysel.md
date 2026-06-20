# Ders 5.1.10 — Go 1.26 SIMD — vektör işlemleri (deneysel)

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.1.9

---

## 1. Bu Nedir?

**SIMD** (Single Instruction Multiple Data), tek CPU komutuyla birden fazla veri elemanını işler. Go 1.26 ile **deneysel vektör işlemleri** compiler/runtime tarafında gelişmektedir — henüz her workload otomatik hızlanmaz.

Fiber handler'larında SIMD doğrudan API değildir; **hot loop**'larınız (JSON parse, checksum, image resize) compiler optimizasyonundan faydalanabilir.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

CPU-bound microservice'lerde vektörleştirme:

- Döngü ağırlıklı numerik işlemlerde throughput artışı
- Benchmark ile doğrulanmadan varsayım yapma
- Deneysel özellik — Go sürüm notlarını takip et

---

## 3. Nasıl Yapılır?

### Basit vektör toplama (benchmark)

```go
func sumScalar(a []float64) float64 {
    var s float64
    for _, v := range a {
        s += v
    }
    return s
}

func BenchmarkSum(b *testing.B) {
    data := make([]float64, 1_000_000)
    for i := range data {
        data[i] = float64(i)
    }
    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        sumScalar(data)
    }
}
```

```bash
GOEXPERIMENT=simd go test -bench=BenchmarkSum -count=5
go test -bench=BenchmarkSum -count=5
# Go 1.26+ sürüm notlarına göre karşılaştır
```

### Fiber bağlamında

SIMD Fiber'ın HTTP parse katmanında runtime tarafından kullanılabilir; senin kodunda:

- Allocation azalt (sync.Pool, stream)
- Hot path'i benchmark + pprof ile bul
- `GOEXPERIMENT` bayraklarını CI'da dokümante et

| Adım | Araç |
|------|------|
| Hot loop bul | pprof CPU |
| Önce/sonra | go test -bench |
| Prod | Deneysel bayrakları staging'de dene |
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. 1M elemanlı float slice toplama benchmark'ı yaz.
2. Go 1.26 ile normal vs experiment (sürüm notlarındaki bayrak) karşılaştır.
3. Fiber handler içinde ağır döngü simüle et — fark var mı not al.
4. Sonuçları "deneysel — prod'a almadan önce doğrula" uyarısıyla raporla.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| SIMD = otomatik 10x hız sanmak | Her kod path vektörleşmez |
| Deneysel bayrağı prod'da körü körüne açmak | Staging benchmark şart |
| Micro-opt before profile | Önce pprof, sonra SIMD denemesi |
| Go sürüm notlarını okumamak | 1.26 experimental API değişebilir |

---

## 6. Mini Quiz

**S1:** SIMD ne yapar?

**S2:** Fiber'da SIMD nasıl etkiler?

**S3:** Neden deneysel?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek komutla çoklu veri elemanı işler
**C2:** Dolaylı — runtime/compiler hot path optimizasyonu
**C3:** API ve davranış sürümler arası evrilebilir

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

CPU-bound handler + benchmark raporu; Go 1.26 release notes'tan SIMD maddesini özetle ve test sonucunla ilişkilendir.

---

## Sonraki Ders

→ [Ders 5.2.1 — `ListenConfig` — tüm alanlar](05-02-01-listenconfig-tum-alanlar.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
