# Ders 1.6.5 — select — birden fazla channel'ı dinle

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**select**, birden fazla channel operasyonunu **eşzamanlı dinleyen** bir switch'tir:

```go
select {
case msg := <-ch1:
    fmt.Println("ch1:", msg)
case msg := <-ch2:
    fmt.Println("ch2:", msg)
case ch3 <- value:
    fmt.Println("ch3'e gonderildi")
default:
    fmt.Println("hicbiri hazir degil")
}
```

Hazır olan case çalışır; birden fazla hazırsa **rastgele** biri seçilir.

Analoji: Telefon santrali — birden fazla hattı dinlersin; ilk konuşanla ilgilenirsin.

---

## 2. Neden Lazım?

Gerçek senaryolar:

- **Timeout:** API yanıtı veya 5 saniye — hangisi önce gelirse
- **İptal:** `context.Done()` veya veri channel'ı
- **Fan-in:** Birden fazla worker'dan sonuç toplama
- **Non-blocking:** `default` ile meşgulken başka iş yap

---

## 3. Nasıl Yapılır?

### Timeout pattern

```go
package main

import (
    "fmt"
    "time"
)

func yavasIslem() <-chan string {
    ch := make(chan string)
    go func() {
        time.Sleep(2 * time.Second)
        ch <- "tamam"
    }()
    return ch
}

func main() {
    select {
    case sonuc := <-yavasIslem():
        fmt.Println(sonuc)
    case <-time.After(500 * time.Millisecond):
        fmt.Println("timeout!")
    }
}
```

### Context iptali (önizleme)

```go
select {
case <-ctx.Done():
    return ctx.Err()
case result := <-resultCh:
    return result
}
```

### Boş select — deadlock

```go
select {} // sonsuza kadar blok — bilincli park
```

### Nil channel in select

```go
var ch chan int // nil
select {
case <-ch: // bu case asla secilmez — devre disi
case <-time.After(time.Second):
    fmt.Println("nil channel case atlandi")
}
```

### for + select döngüsü

```go
for {
    select {
    case v, ok := <-ch:
        if !ok {
            return
        }
        fmt.Println(v)
    case <-ctx.Done():
        return
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-5/main.go` oluştur.
2. İki channel: biri 1 saniye sonra "A", diğeri 2 saniye sonra "B" göndersin.
3. `select` ile hangisinin önce geldiğini yazdır.
4. `time.After(500ms)` ile timeout ekle; üç senaryoyu test et.
5. `default` ile non-blocking receive dene.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| select'te tek case + sonsuz döngü | `ctx.Done()` veya `close` ile çık |
| `default` ile busy loop | `time.Sleep` veya blocking select |
| Timeout unutma | `time.After` veya `context.WithTimeout` |
| Kapalı channel + select | `ok` kontrolü |
| select içinde send deadlock | Buffer veya ayrı goroutine |

---

## 6. Mini Quiz

**S1:** Birden fazla case hazırsa select ne yapar?  
**S2:** `default` case ne zaman çalışır?  
**S3:** Nil channel select'te nasıl davranır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Rastgele birini seçer (fairness garantisi yok ama pratikte dağılır).  
**C2:** Hiçbir diğer case anında hazır değilse — non-blocking.  
**C3:** O case hiç seçilmez; sanki yokmuş gibi.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Üç worker'dan fan-in: her biri kendi channel'ına sonuç yazsın.
- `select` ile ilk biten 3 sonucu topla.
- 10 saniye genel timeout ekle.
- Commit: `ders 1.6.5: select`

---

## Sonraki Ders

→ [Ders 1.6.6 — sync.WaitGroup — goroutine'lerin bitmesini bekle](06-06-sync-waitgroup-goroutine-lerin-bitmesini-bekle.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
