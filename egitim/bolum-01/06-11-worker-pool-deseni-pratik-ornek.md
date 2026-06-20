# Ders 1.6.11 — Worker pool deseni — pratik örnek

🔴 **Seviye:** İleri  
**Süre:** ~50 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**Worker pool**, sabit sayıda goroutine'in paylaşımlı bir **iş kuyruğundan** görev alıp işlemesidir:

```
[Producer] → jobs channel → [Worker 1]
                         → [Worker 2]
                         → [Worker 3]
                                    → results channel → [Collector]
```

Her gelen istek için yeni goroutine açmak yerine N worker sürekli çalışır — bellek ve scheduler baskısı kontrol altında kalır.

Analoji: Bankada 3 gişe (worker) vardır. Müşteriler (işler) kuyruğa girer; gişe boşalınca sıradaki müşteri işlenir.

---

## 2. Neden Lazım?

100.000 thumbnail işi veya 10.000 HTTP callback için 100.000 goroutine açmak:

- Bellek tüketir (her goroutine ~2–8 KB stack)
- OS scheduler'ı yorar
- Rate limit ihlali (harici API)

Worker pool ile **eşzamanlılık üst sınırı** belirlersin: "Aynı anda en fazla 20 iş."

---

## 3. Nasıl Yapılır?

### Klasik worker pool

```go
package main

import (
    "context"
    "fmt"
    "sync"
    "time"
)

func worker(ctx context.Context, id int, jobs <-chan int, results chan<- int, wg *sync.WaitGroup) {
    defer wg.Done()
    for {
        select {
        case <-ctx.Done():
            fmt.Printf("Worker %d iptal\n", id)
            return
        case job, ok := <-jobs:
            if !ok {
                return
            }
            time.Sleep(100 * time.Millisecond) // is simulasyonu
            results <- job * job
            fmt.Printf("Worker %d job %d bitti\n", id, job)
        }
    }
}

func main() {
    const numWorkers = 3
    const numJobs = 10

    ctx, cancel := context.WithCancel(context.Background())
    defer cancel()

    jobs := make(chan int, numJobs)
    results := make(chan int, numJobs)

    var wg sync.WaitGroup
    for w := 1; w <= numWorkers; w++ {
        wg.Add(1)
        go worker(ctx, w, jobs, results, &wg)
    }

    // Isleri gonder
    for j := 1; j <= numJobs; j++ {
        jobs <- j
    }
    close(jobs)

    // Worker'lar bitsin
    go func() {
        wg.Wait()
        close(results)
    }()

    // Sonuclari topla
    for r := range results {
        fmt.Println("Sonuc:", r)
    }
}
```

### Parametreler

| Parametre | Öneri |
|-----------|-------|
| Worker sayısı | CPU-bound: `runtime.NumCPU()`; IO-bound: daha yüksek (10–100) |
| jobs buffer | Burst'e göre; 0 = sıkı senkron |
| results buffer | Worker sayısı kadar genelde yeter |
| ctx | Graceful shutdown için şart |

### errgroup ile hata yönetimi

```go
import "golang.org/x/sync/errgroup"

g, ctx := errgroup.WithContext(context.Background())
jobs := make(chan Job)

for i := 0; i < n; i++ {
    g.Go(func() error {
        for job := range jobs {
            if err := process(ctx, job); err != nil {
                return err // tum grup iptal
            }
        }
        return nil
    })
}
// jobs doldur, close, g.Wait()
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-11/main.go` oluştur.
2. 5 worker, 20 iş; her iş rastgele 50–200ms sürsün.
3. Toplam süreyi ölç; sıralı süre ile karşılaştır.
4. `context.WithTimeout` ile ortada iptal et; worker'ların temiz çıktığını doğrula.
5. Worker sayısını 1, 5, 20 yap — sweet spot'u bul.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sınırsız goroutine | Pool ile sınırla |
| jobs kapatmadan Wait | close(jobs) gönderici bitince |
| results'ta deadlock | Collector veya buffer |
| ctx iptalinde worker takılması | select + ctx.Done() |
| Worker'da panic | recover veya errgroup |

---

## 6. Mini Quiz

**S1:** Worker pool'un ana amacı nedir?  
**S2:** `close(jobs)` kim yapmalı?  
**S3:** IO-bound işlerde worker sayısı CPU sayısından fazla olabilir mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Eşzamanlılığı sınırlayarak kaynak kullanımını kontrol etmek.  
**C2:** İş gönderen (producer); artık iş yok sinyali.  
**C3:** Evet; goroutine IO beklerken CPU boşta kalır.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- URL listesini worker pool ile indiren CLI yaz.
- Worker sayısı `-workers` flag ile ayarlansın.
- Hata olan URL'leri ayrı listele; başarılı olanları süre ile raporla.
- Commit: `ders 1.6.11: worker-pool`

---

## Sonraki Ders

→ [Ders 1.6.12 — Goroutine leak — ne demek, nasıl önlenir?](06-12-goroutine-leak-ne-demek-nasil-onlenir.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
