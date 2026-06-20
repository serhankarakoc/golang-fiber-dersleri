# Ders 1.6.6 — sync.WaitGroup — goroutine'lerin bitmesini bekle

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**WaitGroup**, belirli sayıda goroutine'in tamamlanmasını beklemek için sayaç tutar:

```go
var wg sync.WaitGroup

wg.Add(1)        // sayac +1
go func() {
    defer wg.Done() // sayac -1
    // is...
}()
wg.Wait()        // sayac 0 olana kadar blokla
```

Analoji: Öğretmen 30 öğrenciye sınav dağıttı. Her teslim eden `Done()` der. Öğretmen `Wait()` ile hepsini bekler.

---

## 2. Neden Lazım?

`time.Sleep` güvenilmez — iş 100ms mi 10s mi sürer bilinmez. WaitGroup **gerçek tamamlanma** sinyalidir:

- Paralel HTTP istekleri bitene kadar bekle
- Batch job'taki tüm worker'lar bitsin
- Test teardown — goroutine'ler temizlensin

Main goroutine child'ları beklemeden biterse process sonlanır; WaitGroup bunu önler.

---

## 3. Nasıl Yapılır?

### Temel kalıp

```go
package main

import (
    "fmt"
    "sync"
    "time"
)

func worker(id int, wg *sync.WaitGroup) {
    defer wg.Done()
    time.Sleep(time.Duration(id*100) * time.Millisecond)
    fmt.Printf("Worker %d bitti\n", id)
}

func main() {
    var wg sync.WaitGroup

    for i := 1; i <= 3; i++ {
        wg.Add(1)
        go worker(i, &wg)
    }

    wg.Wait()
    fmt.Println("Tum worker'lar tamamlandi")
}
```

### Add konumu

```go
// DOGRU — goroutine baslamadan once Add
wg.Add(1)
go func() {
    defer wg.Done()
    // ...
}()

// YANLIS — race: Wait goroutine baslamadan Done gorebilir
go func() {
    wg.Add(1) // WaitGroup icinde Add yapma
    defer wg.Done()
}()
```

### WaitGroup pointer geçir

WaitGroup kopyalanmamalı — her zaman `*sync.WaitGroup` geç:

```go
func spawn(wg *sync.WaitGroup) { ... }
```

### Add(0) ve negatif sayaç

`Done()` fazla çağrılırsa panic: **negative WaitGroup counter**.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-6/main.go` oluştur.
2. 10 goroutine rastgele sürede "bitti" yazsın.
3. WaitGroup ile hepsini bekle; toplam süreyi ölç.
4. `Add`'i goroutine içine taşı — race veya erken `Wait` davranışını gözlemle (düzelt).
5. `errgroup` paketine (golang.org/x/sync/errgroup) göz at — hata + WaitGroup birleşimi.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| WaitGroup'u value olarak kopyalamak | Pointer geç |
| Add'ı goroutine içinde | Add, go'dan önce |
| Done unutma | `defer wg.Done()` |
| Wait + deadlock (aynı goroutine) | Wait'ı child'da çağırma |
| Sayacı yanlış hesaplama | Kaç goroutine varsa o kadar Add |

---

## 6. Mini Quiz

**S1:** `wg.Add(3)` ve 2 `Done()` sonrası `Wait` ne yapar?  
**S2:** WaitGroup neden kopyalanmamalı?  
**S3:** WaitGroup ile channel bekleme arasındaki fark?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Üçüncü `Done()` gelene kadar bloklanır.  
**C2:** Kopya ayrı sayaç tutar; bekleme bozulur.  
**C3:** WaitGroup sadece "bitti" sayar; veri iletmez. Channel hem senkronize eder hem veri taşır.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- 5 URL'ye paralel GET; WaitGroup ile bitişi bekle.
- Her goroutine sonucu (status code) mutex'siz ayrı slice index'ine yaz — sonra birleştir.
- Commit: `ders 1.6.6: waitgroup`

---

## Sonraki Ders

→ [Ders 1.6.7 — sync.Mutex ve sync.RWMutex — kilitleme](06-07-sync-mutex-ve-sync-rwmutex-kilitleme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
