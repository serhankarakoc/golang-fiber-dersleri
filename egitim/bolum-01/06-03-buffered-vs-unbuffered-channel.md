# Ders 1.6.3 — Buffered vs unbuffered channel

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

Channel iki modda oluşturulur:

```go
unbuf := make(chan int)     // kapasite 0 — unbuffered
buf   := make(chan int, 10) // kapasite 10 — buffered
```

| | Unbuffered | Buffered |
|---|------------|----------|
| Kapasite | 0 | N > 0 |
| Send | Alıcı hazır olana kadar **blok** | Buffer dolana kadar blok **yok** |
| Receive | Gönderen hazır olana kadar **blok** | Buffer boşalana kadar blok |
| Senkronizasyon | Anlık el sıkışma (handshake) | Kuyruk gibi |

Analoji: Unbuffered = canlı telefon görüşmesi (iki taraf aynı anda hazır). Buffered = sesli mesaj kutusu (10 mesaj birikir, sonra dolunca bekler).

---

## 2. Neden Lazım?

**Unbuffered:** Sıkı senkronizasyon — "aldım, devam et" garantisi. Pipeline adımları arasında.

**Buffered:** Üretici-tüketici hız farkını yumuşatır. Ani yük spike'larında kısa kuyruk. Dikkat: buffer sonsuz büyümez — kapasite aşılınca yine bloklanır.

Yanlış buffer boyutu goroutine leak veya bellek şişmesine yol açabilir.

---

## 3. Nasıl Yapılır?

### Unbuffered — handshake

```go
package main

import "fmt"

func main() {
    ch := make(chan string)

    go func() {
        fmt.Println("Gonderiyorum...")
        ch <- "veri" // main alana kadar bekler
        fmt.Println("Gonderildi!")
    }()

    fmt.Println("Bekliyorum...")
    msg := <-ch
    fmt.Println("Aldim:", msg)
}
```

### Buffered — kuyruk

```go
func main() {
    ch := make(chan int, 3)

    ch <- 1 // blok yok
    ch <- 2 // blok yok
    ch <- 3 // blok yok
    // ch <- 4 // BLOK — buffer dolu, alici yok

    fmt.Println(<-ch) // 1
    fmt.Println(<-ch) // 2
    fmt.Println(<-ch) // 3
}
```

### len ve cap

```go
ch := make(chan int, 5)
ch <- 1
ch <- 2
fmt.Println(len(ch)) // 2 — kuyruktaki eleman
fmt.Println(cap(ch)) // 5 — kapasite
```

### Ne zaman hangisi?

```
Anlik senkronizasyon / pipeline adimi  →  unbuffered
Uretici hizli, tuketici yavas           →  buffered (olculu kapasite)
Iptal sinyali                            →  genelde unbuffered veya cap=1
Worker pool is kuyrugu                   →  buffered (is sayisina gore)
```
### Üretim ipuçları

- `internal/` dışa açılmasın; public API sadece HTTP endpoint.
- Config tek yerden (`config.Load()`); magic string dağınıklığını önle.
- Makefile ile `run`, `test`, `migrate` komutlarını standartlaştır.


---

## 4. Dene

1. `alistirmalar/ders-1-6-3/main.go` oluştur.
2. Kapasite 2'lı buffered channel oluştur.
3. 3 send dene — üçüncüsünün bloklandığını görmek için ayrı goroutine'de timeout kullan.
4. Bir receive ekle; bloklanan send'in devam ettiğini gözlemle.
5. Aynı senaryoyu unbuffered ile tekrarla; farkı not al.

```go
select {
case ch <- 4:
    fmt.Println("gonderildi")
case <-time.After(100 * time.Millisecond):
    fmt.Println("buffer dolu, bloklandi")
}
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Dev buffer (10000) "güvenlik" için | Gerçek ihtiyaca göre boyutla |
| Unbuffered'da tek goroutine send+receive | Deadlock |
| Buffer dolu → goroutine leak | Tüketici veya `close` |
| len(ch) ile "boş mu" kararı | Race; select veya sync kullan |
| Buffered = senkron değil | Sadece gecikmeli async |

---

## 6. Mini Quiz

**S1:** `make(chan int, 0)` ile `make(chan int)` aynı mı?  
**S2:** Buffer doluyken send ne yapar?  
**S3:** Unbuffered channel'da send ve receive hangi sırada eşleşir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Evet; kapasite 0 = unbuffered.  
**C2:** Alıcı boşaltana kadar bloklanır.  
**C3:** Hangisi önce gelirse; eş anlı handshake — ikisi de hazır olunca veri aktarılır.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Kapasite 100'lük buffered channel ile 1000 iş üreten producer yaz.
- 5 consumer goroutine ile tüket (worker pool önizlemesi).
- `len(ch)` ile kuyruk derinliğini periyodik logla.
- Commit: `ders 1.6.3: buffered-unbuffered`

---

## Sonraki Ders

→ [Ders 1.6.4 — Channel kapatma: close(ch) ve for range](06-04-channel-kapatma-close-ch-ve-for-range.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
