# Ders 1.6.9 — context.Context — iptal, deadline, timeout, değer taşıma

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

**context.Context**, goroutine ağacına **iptal sinyali**, **deadline/timeout** ve **istek kapsamlı değerler** taşır:

```go
ctx := context.Background() // kok context

// Iptal edilebilir
ctx, cancel := context.WithCancel(ctx)
defer cancel()

// Timeout
ctx, cancel := context.WithTimeout(ctx, 5*time.Second)
defer cancel()
```

İptal edildiğinde `ctx.Done()` channel'ı kapanır:

```go
select {
case <-ctx.Done():
    return ctx.Err() // context.Canceled veya context.DeadlineExceeded
case result := <-workCh:
    return result
}
```

Analoji: Context bir **genel anahtar**dır — kapıyı (işlemi) istediğin zaman kilitleyebilirsin; tüm odalar (alt goroutine'ler) sinyali alır.

---

## 2. Neden Lazım?

HTTP isteği iptal edildiğinde (kullanıcı sayfayı kapattı) arka plandaki DB sorgusu ve harici API çağrısı da durmalı — kaynak israfı ve tutarsızlık önlenir.

Fiber/HTTP handler'dan gelen `c.Context()` veya `r.Context()` tüm katmanlara geçirilir:

```
Handler ctx → Service ctx → Repo ctx → db.QueryContext(ctx, ...)
```

---

## 3. Nasıl Yapılır?

### WithCancel

```go
package main

import (
    "context"
    "fmt"
    "time"
)

func worker(ctx context.Context, id int) {
    for {
        select {
        case <-ctx.Done():
            fmt.Printf("Worker %d iptal: %v\n", id, ctx.Err())
            return
        default:
            fmt.Printf("Worker %d calisiyor...\n", id)
            time.Sleep(500 * time.Millisecond)
        }
    }
}

func main() {
    ctx, cancel := context.WithCancel(context.Background())

    go worker(ctx, 1)

    time.Sleep(1200 * time.Millisecond)
    cancel() // tum alt islemlere iptal sinyali
    time.Sleep(100 * time.Millisecond)
}
```

### WithTimeout / WithDeadline

```go
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
defer cancel()

ctx, cancel = context.WithDeadline(context.Background(), time.Now().Add(2*time.Second))
defer cancel()
```

Timeout dolunca otomatik `cancel()` çağrılır.

### WithValue — dikkatli kullan

```go
type ctxKey string
const requestIDKey ctxKey = "request_id"

ctx = context.WithValue(ctx, requestIDKey, "abc-123")

func getRequestID(ctx context.Context) string {
    v, _ := ctx.Value(requestIDKey).(string)
    return v
}
```

Sadece **request-scoped** metadata için (trace ID, auth claims). Opsiyonel parametreleri context'e doldurma anti-pattern'dir.

### Context kuralları

1. Context **ilk parametre** olur: `func Do(ctx context.Context, ...)`
2. **Asla nil geçme** — `context.Background()` veya `TODO()`
3. Context **iptal edilemez** — sadece child türet
4. `cancel()` **defer** ile çağır — leak önle
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-9/main.go` oluştur.
2. Uzun süren `slowQuery(ctx)` simülasyonu yaz.
3. 1 saniye timeout ile çağır; `context.DeadlineExceeded` yakala.
4. Cancel ile manuel iptal senaryosu test et.
5. `WithValue` ile request ID taşı; log'da yazdır.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| cancel() çağırmamak | defer cancel() — timer leak |
| Context'i struct'ta saklamak | Fonksiyon parametresi olarak geç |
| Her şeyi WithValue'a koymak | Sadece request metadata |
| ctx.Done() kontrolü yok | Uzun döngü/IO'da select veya ctx kontrol |
| Background'u handler'da kullanmak | HTTP/Fiber context'ini geç |

---

## 6. Mini Quiz

**S1:** `ctx.Done()` ne zaman kapanır?  
**S2:** `context.WithTimeout` süre dolunca hangi hatayı döner?  
**S3:** Context neden struct field olmamalı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Context iptal edildiğinde veya deadline aşıldığında.  
**C2:** `context.DeadlineExceeded`  
**C3:** Yaşam döngüsü belirsizleşir; iptal sinyali geç veya kaybolur.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Simüle HTTP handler: 3 saniye süren iş; client 1 saniyede disconnect simüle et (`WithTimeout`).
- Tüm alt fonksiyonlara ctx geç; iptal propagasyonunu doğrula.
- Commit: `ders 1.6.9: context-temel`

---

## Sonraki Ders

→ [Ders 1.6.10 — Context tree: WithCancel, WithTimeout, WithDeadline, WithValue](06-10-context-tree-withcancel-withtimeout-withdeadline-withvalue.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
