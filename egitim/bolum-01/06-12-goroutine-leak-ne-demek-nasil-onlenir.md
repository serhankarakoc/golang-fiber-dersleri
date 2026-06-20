# Ders 1.6.12 — Goroutine leak — ne demek, nasıl önlenir?

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**Goroutine leak**, sonlanması gereken bir goroutine'in **sonsuz blokta** kalmasıdır. Process ayakta kaldıkça bu goroutine bellek ve scheduler kaynağı tüketmeye devam eder.

Tipik leak senaryoları:

```go
// 1. Channel'dan okuma — gonderen hic gelmez
go func() {
    v := <-ch // sonsuza kadar bekler
}()

// 2. Channel'a yazma — alici yok
go func() {
    ch <- data // alici yoksa blok
}()

// 3. context cancel edilmedi
go func() {
    for {
        doWork() // ctx.Done() dinlenmiyor
    }
}()

// 4. WaitGroup Done unutuldu
go func() {
    // wg.Done() yok — wg.Wait() sonsuz
}()
```

Analoji: Musluk açık bırakılmış musluk — su (kaynak) sürekli akar, kimse kapatmaz.

---

## 2. Neden Lazım?

Production'da leak:

- Bellek yavaş yavaş artar (OOM kill)
- Goroutine sayısı binleri bulur (`runtime.NumGoroutine()`)
- CPU scheduler overhead artar
- Debug zor — leak sessiz birikir

Her HTTP isteğinde leak eden bir goroutine = trafik arttıkça çöküş.

---

## 3. Nasıl Yapılır?

### Leak örneği ve düzeltme

```go
package main

import (
    "context"
    "fmt"
    "runtime"
    "time"
)

// LEAK — alici yok
func leakOrnek() {
    ch := make(chan int)
    go func() {
        ch <- 42 // sonsuza kadar blok
    }()
}

// DUZELTME 1 — buffered channel veya alici
func duzeltBuffered() {
    ch := make(chan int, 1)
    go func() {
        ch <- 42
    }()
    <-ch
}

// DUZELTME 2 — context ile iptal
func duzeltContext(ctx context.Context) {
    ch := make(chan int)
    go func() {
        select {
        case ch <- 42:
        case <-ctx.Done():
            return
        }
    }()
    select {
    case v := <-ch:
        fmt.Println(v)
    case <-ctx.Done():
        return
    }
}

func main() {
    fmt.Println("Baslangic goroutine:", runtime.NumGoroutine())

    leakOrnek()
    time.Sleep(100 * time.Millisecond)
    fmt.Println("Leak sonrasi:", runtime.NumGoroutine()) // artti

    ctx, cancel := context.WithTimeout(context.Background(), time.Second)
    defer cancel()
    duzeltContext(ctx)
}
```

### Önleme checklist

```
□ Her goroutine'in cikis yolu var mi? (ctx, close, timeout)
□ Send/receive eslesiyor mu?
□ defer wg.Done() / defer cancel() var mi?
□ for range kapali channel veya ctx.Done() ile mi bitiyor?
□ Test teardown'da goroutine kalmiyor mu?
```

### pprof ile tespit

```go
import _ "net/http/pprof"
// go tool pprof http://localhost:6060/debug/pprof/goroutine
```

### Test'te leak kontrolü

```go
func TestNoLeak(t *testing.T) {
    before := runtime.NumGoroutine()
    runFunctionUnderTest()
    time.Sleep(100 * time.Millisecond)
    after := runtime.NumGoroutine()
    if after > before {
        t.Fatalf("goroutine leak: before=%d after=%d", before, after)
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-12/main.go` oluştur.
2. Bilerek leak eden 3 farklı örnek yaz.
3. Her biri için `runtime.NumGoroutine()` ile sayım yap.
4. Context, buffer ve `close` ile düzelt.
5. `-race` olmadan bile goroutine sayısı artışını gözlemle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Fire-and-forget goroutine | Çıkış yolu tanımla |
| Unbuffered send, alıcı yok | Buffer veya ctx |
| cancel() unutma | defer cancel() |
| Sonsuz for + blocking IO | ctx veya timeout |
| Test sonrası goroutine | Teardown bekle |

---

## 6. Mini Quiz

**S1:** Goroutine leak'in belirtisi nedir?  
**S2:** `make(chan int)` üzerinde send leak nasıl oluşur?  
**S3:** `runtime.NumGoroutine()` ne işe yarar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Zamanla artan goroutine sayısı ve bellek; iş bitse de goroutine kalmaya devam eder.  
**C2:** Alıcı olmadan send bloklanır; goroutine sonsuza kadar bekler.  
**C3:** Anlık goroutine sayısını verir; leak şüphesinde karşılaştırma için kullanılır.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Leak eden mini HTTP handler yaz (yanıt dönmeden goroutine blokta).
- Düzeltilmiş versiyon: request context ile iptal.
- Test ile goroutine sayısı kontrolü ekle.
- Commit: `ders 1.6.12: goroutine-leak`

---

## Sonraki Ders

→ [Ders 1.6.13 — Go 1.26: goroutine leak profili (GOEXPERIMENT=goroutineleakprofile)](06-13-go-1-26-goroutine-leak-profili-goexperiment-goroutineleakprofile.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
