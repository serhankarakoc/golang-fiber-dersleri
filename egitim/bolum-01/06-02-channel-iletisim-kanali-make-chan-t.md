# Ders 1.6.2 — Channel — iletişim kanalı, make(chan T)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**Channel**, goroutine'ler arasında veri iletmek için tip güvenli bir **boru**dur:

```go
ch := make(chan int)   // unbuffered int channel
ch <- 42               // gönder (send)
v := <-ch              // al (receive)
```

Go sloganı: *"Don't communicate by sharing memory; share memory by communicating."*  
Paylaşımlı değişken + mutex yerine channel ile veri aktarımı tercih edilir.

Analoji: Channel bir **boru hattı**dır. Bir uçtan konserve (veri) koyarsın, diğer uçtan alırsın. Unbuffered boruda gönderen, alıcı hazır olana kadar bekler.

---

## 2. Neden Lazım?

Goroutine'ler birbirinden bağımsız çalışır; sonuçları birleştirmek gerekir:

```
[Goroutine A] ──result──► [channel] ──► [main goroutine]
[Goroutine B] ──result──►     ▲
```

HTTP handler'da arka plan işi bitince sonucu ana akışa iletmek, worker'lara iş dağıtmak veya iptal sinyali göndermek için channel temel araçtır.

---

## 3. Nasıl Yapılır?

### Oluşturma ve kullanım

```go
package main

import "fmt"

func main() {
    mesajlar := make(chan string)

    go func() {
        mesajlar <- "Merhaba"
        mesajlar <- "Dunya"
    }()

    fmt.Println(<-mesajlar) // Merhaba
    fmt.Println(<-mesajlar) // Dunya
}
```

### Tip parametresi

```go
chInt := make(chan int)
chBool := make(chan bool)
chStruct := make(chan User)

// Sadece send veya sadece receive — derleme zamanı kısıtı
var sendOnly chan<- int = chInt
var recvOnly <-chan int = chInt
```

### Fonksiyonlara channel geçirme

```go
func uretici(out chan<- int) {
    for i := 0; i < 5; i++ {
        out <- i
    }
}

func tuketici(in <-chan int) {
    for v := range in {
        fmt.Println("aldim:", v)
    }
}

func main() {
    ch := make(chan int)
    go uretici(ch)
    tuketici(ch) // close olmadan range sonsuza kadar bekler — Ders 1.6.4
}
```

### Nil channel

```go
var ch chan int // nil
// ch <- 1  // sonsuza kadar bloklanir (deadlock)
```

Nil channel'a send/receive **sonsuz blok** — `select` içinde devre dışı bırakmak için kullanılır (Ders 1.6.5).
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-2/main.go` oluştur.
2. `make(chan int)` ile channel oluştur.
3. Bir goroutine 1'den 5'e kadar sayı göndersin.
4. Main goroutine bu sayıları alsın ve yazdırsın.
5. `chan<-` ve `<-chan` direction kullanan iki fonksiyona böl.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Unbuffered'da alıcı yok → deadlock | Alıcı goroutine başlat |
| Kapatılmamış channel'da `range` | `close(ch)` veya iptal mekanizması |
| Channel'ı global paylaşım | Parametre olarak geç; sahipliği netleştir |
| Her şeyi channel ile yapmak | Basit sayaç için Mutex yeterli olabilir |
| Nil channel'a send | Önce `make` ile oluştur |

---

## 6. Mini Quiz

**S1:** `make(chan int)` ne döner?  
**S2:** `ch <- v` ve `<-ch` ne yapar?  
**S3:** `chan<- int` ile `chan int` arasındaki fark nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Kullanıma hazır, boş bir int channel.  
**C2:** Sırasıyla send (gönder) ve receive (al).  
**C3:** `chan<- int` sadece send; derleyici yanlışlıkla receive'ı engeller.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- İki goroutine: biri 1..10 üretsin, diğeri karelerini hesaplayıp ikinci channel'a yazsın.
- Main sonuçları yazdırsın.
- Directional channel tipleri kullan.
- Commit: `ders 1.6.2: channel-temel`

---

## Sonraki Ders

→ [Ders 1.6.3 — Buffered vs unbuffered channel](06-03-buffered-vs-unbuffered-channel.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
