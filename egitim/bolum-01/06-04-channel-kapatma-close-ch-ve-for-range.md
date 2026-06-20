# Ders 1.6.4 — Channel kapatma: close(ch) ve for range

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

Channel'ı **`close(ch)`** ile kapatırsın. Kapatma şu anlama gelir:

- Daha fazla **send yapılamaz** (panic)
- **Receive** devam eder; buffer'daki veriler okunur
- Buffer boşalınca receive **sıfır değer + ok=false** döner

```go
v, ok := <-ch
if !ok {
    fmt.Println("channel kapandi")
}
```

**for range** kapalı channel'da otomatik çıkar:

```go
for v := range ch {
    fmt.Println(v)
}
// channel kapandiginda dongu biter
```

Kural: **Sadece gönderici kapatır** — alıcı kapatmaz.
Günlük hayat analojisi:

> Havaalanı **güvenlik kontrolü** gibidir: her yolcu (istek) X-ray'den (logger) geçer, bilet kontrol edilir (auth), tehlikeli eşya alınır (CORS/CSRF). Kontrol sırası yanlışsa ya herkes içeri girer ya da kimse geçemez.


---

## 2. Neden Lazım?

Tüketiciye "daha veri gelmeyecek" sinyali vermek gerekir. Kapatılmazsa:

```go
for {
    v := <-ch // sonsuza kadar bekler — goroutine leak
}
```

Producer bittiğinde `close` ile tüketicinin `range` döngüsünden çıkması sağlanır.

---

## 3. Nasıl Yapılır?

### Temel kalıp

```go
package main

import "fmt"

func uretici(out chan<- int) {
    for i := 1; i <= 5; i++ {
        out <- i
    }
    close(out) // ben bitirdim — tuketici ciksin
}

func main() {
    ch := make(chan int)
    go uretici(ch)

    for v := range ch {
        fmt.Println(v)
    }
    fmt.Println("tum veriler alindi")
}
```

### Kapalı channel'dan okuma

```go
ch := make(chan int, 2)
ch <- 1
ch <- 2
close(ch)

v1, ok1 := <-ch // 1, true
v2, ok2 := <-ch // 2, true
v3, ok3 := <-ch // 0, false — kapali ve bos
```

### Kapalı channel'a send → panic

```go
close(ch)
// ch <- 1 // panic: send on closed channel
```

### Birden fazla tüketici

Tüm tüketiciler aynı channel'ı okur; her mesaj **tek bir** tüketiciye gider. Her tüketiciye kopya lazımsa fan-out pattern veya ayrı channel gerekir.
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. `alistirmalar/ders-1-6-4/main.go` oluştur.
2. Producer 1..10 göndersin, `close(ch)` yapsın.
3. Consumer `for range` ile okusun.
4. Kapatma sonrası `v, ok := <-ch` ile `ok == false` doğrula.
5. Bilerek kapalı channel'a send dene; panic'i gözlemle (recover ile yakala).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Middleware'de `c.Body()` tüketip handler'a bırakmamak | Body bir kez okunur; kopyala veya Bind kullan |
| Auth'u Logger'dan önce koymak | Önce RequestID+Logger; auth korunan route grubunda |
| Alıcının `close` yapması | Sadece sender kapatır |
| İki kez `close` | panic — sync.Once veya flag |
| `close` unutulması | `range` sonsuz bekler |
| Kapalı channel'da send | panic |
| Her send sonrası close | Tüm veriler gönderildikten sonra bir kez |

---

## 6. Mini Quiz

**S1:** Kapalı ve boş channel'dan receive ne döner?  
**S2:** `for range ch` ne zaman biter?  
**S3:** Kim `close(ch)` çağırmalı?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Sıfır değer ve `ok=false`.  
**C2:** Channel kapatıldığında ve buffer boşaldığında.  
**C3:** Gönderici (sender); alıcı asla kapatmaz.

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

- Dosya satırlarını okuyup channel'a yazan producer; `for range` ile yazdıran consumer.
- Hata durumunda channel kapatmadan önce hata channel'ına bildir (hata + veri pattern).
- Commit: `ders 1.6.4: channel-close-range`

---

## Sonraki Ders

→ [Ders 1.6.5 — select — birden fazla channel'ı dinle](06-05-select-birden-fazla-channel-i-dinle.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
