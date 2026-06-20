# Ders 1.8.1 — Green Tea GC — varsayılan çöp toplayıcı, nasıl çalışır?

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**Green Tea GC**, Go 1.26 ile **varsayılan** hale gelen yeni nesil çöp toplayıcıdır (garbage collector). Program çalışırken kullanılmayan bellek bloklarını otomatik temizler; sen `free()` veya `delete` yazmazsın.

Analoji: Restoran mutfağında bulaşıklar birikince eski sistemde **tüm servis dururdu** (stop-the-world GC). Green Tea GC ise **servis devam ederken** küçük partiler halinde temizlik yapar — müşteri (istek) daha az bekler.

```
Go 1.25 ve öncesi  →  Önceki nesil GC (varsayılan)
Go 1.26           →  Green Tea GC (varsayılan)
```

Temel fark: Bellek taraması ve temizliği daha **artımlı** (incremental) ve **eşzamanlı** (concurrent) yapılır. Özellikle çok nesne üreten API sunucularında GC duraklamaları (pause) belirgin şekilde kısalır.

---

## 2. Neden Lazım?

Fiber ile yazdığın bir API saniyede binlerce istek alır. Her istek geçici struct, slice ve string üretir. GC yavaşsa:

- Yanıt süreleri (latency) artar
- P99 gecikmeleri sıçrar
- CPU GC'ye harcanır, iş mantığına değil

Green Tea GC, Go 1.26'nın en büyük runtime kazanımlarından biridir. Production'da **hiçbir şey yapmadan** daha iyi GC davranışı alırsın — sadece Go 1.26.4 kullanman yeterli.

| Senaryo | Green Tea GC etkisi |
|---------|---------------------|
| Yüksek QPS REST API | Daha düşük GC pause |
| WebSocket / SSE | Uzun ömürlü bağlantılarda daha stabil bellek |
| Batch işlem | Büyük allocation dalgalarında daha yumuşak temizlik |

---

## 3. Nasıl Yapılır?

### GC metriklerini okuma

```go
package main

import (
    "fmt"
    "runtime"
    "runtime/debug"
)

func main() {
    // Green Tea GC Go 1.26'da varsayılan; debug.SetGCPercent ile eşik ayarlanabilir
    debug.SetGCPercent(100) // varsayılan: heap 2x büyüyünce GC tetiklenir

    var stats runtime.MemStats
    runtime.ReadMemStats(&stats)

    fmt.Printf("Heap tahsis: %d KB\n", stats.HeapAlloc/1024)
    fmt.Printf("GC çalışma sayısı: %d\n", stats.NumGC)
    fmt.Printf("Son GC pause: %v\n", stats.PauseNs[(stats.NumGC+255)%256])
}
```

### Allocation baskısı simülasyonu

```go
package main

import (
    "fmt"
    "runtime"
    "time"
)

func allocateBurst(n int) {
    for i := 0; i < n; i++ {
        _ = make([]byte, 1024) // her tur 1 KB
    }
}

func main() {
    var before, after runtime.MemStats
    runtime.ReadMemStats(&before)

    start := time.Now()
    for j := 0; j < 1000; j++ {
        allocateBurst(10_000)
    }
    elapsed := time.Since(start)

    runtime.ReadMemStats(&after)
    fmt.Printf("Süre: %v, GC sayısı: %d\n",
        elapsed, after.NumGC-before.NumGC)
}
```

### GOGC ortam değişkeni

```powershell
# GC daha agresif (daha az bellek, daha sık GC)
$env:GOGC = "50"
go run .

# GC daha tembel (daha çok bellek, daha az GC)
$env:GOGC = "200"
go run .
```

Green Tea GC altında bu ayarlar aynı şekilde çalışır; fark GC algoritmasının kendisindedir.
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. Go 1.26.4 kurulu olduğunu doğrula: `go version`
2. `alistirmalar/ders-1-8-1/` klasöründe yukarıdaki allocation simülasyonunu çalıştır.
3. `GODEBUG=gctrace=1 go run .` ile GC loglarını izle — her satır bir GC döngüsünü gösterir.
4. Aynı kodu Go 1.25 ile (varsa) karşılaştır; GC pause satırlarındaki `pause` değerlerine bak.
5. Fiber API'de 1000 istek at (`hey -n 1000 -c 50 http://localhost:3000/api/items`) ve GC metriklerini önce/sonra kaydet.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Middleware'de `c.Body()` tüketip handler'a bırakmamak | Body bir kez okunur; kopyala veya Bind kullan |
| Auth'u Logger'dan önce koymak | Önce RequestID+Logger; auth korunan route grubunda |
| GC'yi tamamen kapatmaya çalışmak (`GOGC=off`) | Sadece özel benchmark senaryolarında; production'da bellek sızıntısı riski |
| Her allocation'ı "GC yavaşlatır" diye micro-optimize etmek | Önce profil al (`pprof`); gerçek darboğazı ölç |
| `runtime.GC()` her istekte çağırmak | GC zaten otomatik; manuel tetikleme latency'yi kötüleştirir |
| Eski Go sürümünde Green Tea GC beklemek | Go 1.26+ gerekli; sürümü kontrol et |
| GC pause ile toplam süreyi karıştırmak | `gctrace` çıktısında `pause` ms cinsinden; toplam throughput'a da bak |

---

## 6. Mini Quiz

**S1:** Green Tea GC hangi Go sürümünde varsayılan oldu?

**S2:** `GOGC=100` ne anlama gelir?

**S3:** `runtime.ReadMemStats` ile hangi iki metrik GC davranışını anlamaya yardımcı olur?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go 1.26.

**C2:** Canlı heap, son GC sonrası heap'in 2 katına ulaşınca yeni GC tetiklenir (100 = %100 artış eşiği).

**C3:** `NumGC` (toplam GC sayısı) ve `PauseNs` (duraklama süreleri).

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

**Görev:** Küçük bir Fiber endpoint'i yaz; her istekte 100 adet 4 KB'lık slice üretsin.

- `GODEBUG=gctrace=1` ile 500 istek sonrası GC log özetini kaydet.
- `runtime.MemStats` ile heap ve GC sayısını JSON olarak `/debug/mem` endpoint'inde döndür.
- 5 maddelik not: Green Tea GC'nin API latency'sine etkisini kendi gözleminle açıkla.

**Başarı kriteri:** GC trace okuyabiliyor ve `NumGC` ile pause ilişkisini bir cümleyle anlatabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.2 — GOEXPERIMENT=nogreenteagc — geri dönüş (geçici)](08-02-goexperiment-nogreenteagc-geri-donus-gecici.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
