# Ders 1.6.1 — Goroutine — go func() ile paralel çalıştırma

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**Goroutine**, Go runtime tarafından yönetilen hafif bir iş parçacığıdır (thread). OS thread'inden çok daha ucuzdur — binlerce goroutine aynı programda çalışabilir.

Başlatmak için `go` anahtar kelimesi kullanılır:

```go
go fmt.Println("Merhaba goroutine")

// veya anonim fonksiyon
go func() {
    fmt.Println("Arka planda calisiyorum")
}()
```

Analoji: Ana program **şef**tir. `go` demek mutfağa "bu işi paralel yap" demektir — şef tencereye bakmaya devam eder, aşçı (goroutine) arka planda çalışır.

**Önemli:** Goroutine **paralel** (çok çekirdek) veya **eşzamanlı** (tek çekirdek, zaman paylaşımı) olabilir. Go bunu runtime'a bırakır.

---

## 2. Neden Lazım?

Web API'lerde tipik senaryolar:

- Üç farklı servisten veri çek (DB, cache, harici API) — sıralı 300ms yerine paralel ~100ms
- Log/metric gönderimi ana yanıtı bekletmesin
- WebSocket bağlantıları — her istemci bir goroutine

Go'nun "CSP" (Communicating Sequential Processes) felsefesi: paylaşımlı bellek yerine **channel ile iletişim** (sonraki dersler).

---

## 3. Nasıl Yapılır?

### Basit goroutine

```go
package main

import (
    "fmt"
    "time"
)

func selam(isim string) {
    fmt.Printf("Selam, %s!\n", isim)
}

func main() {
    go selam("Ayse")
    go selam("Mehmet")

    time.Sleep(100 * time.Millisecond) // goroutine'lerin bitmesini bekle (gecici cozum)
    fmt.Println("Ana program bitti")
}
```

### Closure dikkat — döngü tuzağı

```go
// YANLIS — tum goroutine'ler ayni i'yi gorebilir
for i := 0; i < 3; i++ {
    go func() {
        fmt.Println(i) // genelde 3, 3, 3
    }()
}

// DOGRU — parametre ile kopyala
for i := 0; i < 3; i++ {
    go func(n int) {
        fmt.Println(n) // 0, 1, 2 (sira karisik olabilir)
    }(i)
}
```

### Ana goroutine vs child

```go
func main() {          // ana goroutine
    go worker()        // child goroutine
    // main biterse process sonlanir — child yarıda kalabilir!
}
```

Bu yüzden `time.Sleep` geçici çözümdür; gerçek projede `sync.WaitGroup`, channel veya `context` kullanırsın (Ders 1.6.4–1.6.10).

### GOMAXPROCS

```go
import "runtime"

fmt.Println(runtime.GOMAXPROCS(0)) // varsayilan: CPU cekirdek sayisi
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-1/main.go` oluştur.
2. 5 goroutine başlat; her biri `id` yazdırsın (closure tuzağına düşme).
3. `time.Sleep` ile bekle; çıktıda 5 farklı id gördüğünü doğrula.
4. Sleep'i kaldır; programın erken bittiğini gözlemle.
5. `sync.WaitGroup` ekle (Ders 1.6.6 önizlemesi) — Sleep olmadan düzgün bekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Main bitince child yarıda kalır | WaitGroup, channel veya context |
| Döngüde closure tuzağı | Parametre geç veya local kopya |
| Goroutine sayısını sınırsız artırma | Worker pool (Ders 1.6.11) |
| Paylaşılan değişkeni kilitsiz yazma | Mutex veya channel (Ders 1.6.7) |
| `time.Sleep` ile "senkronizasyon" | Gerçek senkronizasyon primitifi kullan |

---

## 6. Mini Quiz

**S1:** `go f()` çağrısı ne zaman döner?  
**S2:** Goroutine ile OS thread arasındaki ilişki nedir?  
**S3:** Main fonksiyon bittiğinde child goroutine'lere ne olur?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `f`'i ayrı goroutine'de **zamanlamak** için hemen döner; `f`'in bitmesini beklemez.  
**C2:** M:N model — birçok goroutine az sayıda OS thread üzerinde çalışır.  
**C3:** Process sonlanır; bekleyen child'lar öldürülür (tamamlanmamış olabilirler).

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- 10 URL'ye paralel HTTP GET atan program yaz (`net/http`).
- Her istek ayrı goroutine; sonuçları channel'a gönder (Ders 1.6.2 hazırlığı).
- Toplam süreyi sıralı vs paralel karşılaştır.
- Commit: `ders 1.6.1: goroutine-temel`

---

## Sonraki Ders

→ [Ders 1.6.2 — Channel — iletişim kanalı, make(chan T)](06-02-channel-iletisim-kanali-make-chan-t.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
