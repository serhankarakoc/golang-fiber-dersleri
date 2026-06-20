# Ders 1.6.8 — sync.Once, sync.Map, sync.Pool

🔴 **Seviye:** Orta→İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

`sync` paketinde mutex dışında üç sık kullanılan primitif vardır:

| Tip | Amaç |
|-----|------|
| `sync.Once` | Fonksiyonu **tam bir kez** çalıştır |
| `sync.Map` | Eşzamanlı güvenli `map` (özel kullanım) |
| `sync.Pool` | Geçici nesne **havuzu** — GC baskısını azalt |

```go
var once sync.Once
once.Do(func() {
    // singleton init — sadece bir kez
})
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

**Once:** DB bağlantısı, config yükleme — 100 goroutine çağırsa bile init bir kez.

**Map:** `map` + `Mutex` her projede yazılır; `sync.Map` belirli erişim kalıplarında daha iyi (çok okuma, az yazma, key set stabil).

**Pool:** HTTP buffer, JSON encoder gibi sık allocate/free nesneleri yeniden kullan — allocation ve GC pause azalır.

---

## 3. Nasıl Yapılır?

### sync.Once — singleton

```go
package main

import (
    "fmt"
    "sync"
)

var (
    instance *Database
    once     sync.Once
)

type Database struct{ DSN string }

func GetDB() *Database {
    once.Do(func() {
        fmt.Println("DB baglantisi kuruluyor...")
        instance = &Database{DSN: "postgres://localhost/app"}
    })
    return instance
}

func main() {
    var wg sync.WaitGroup
    for i := 0; i < 10; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            db := GetDB()
            fmt.Println(db.DSN)
        }()
    }
    wg.Wait()
    // "DB baglantisi kuruluyor..." sadece 1 kez
}
```

### sync.Map

```go
var m sync.Map

m.Store("user:1", "Ayse")
m.Store("user:2", "Mehmet")

if v, ok := m.Load("user:1"); ok {
    fmt.Println(v)
}

m.Delete("user:2")

m.Range(func(key, value any) bool {
    fmt.Println(key, value)
    return true // false → range durur
})
```

`LoadOrStore`, `CompareAndSwap` gibi atomik operasyonlar da vardır.

**Ne zaman normal map+Mutex?** Sık yazma, tip güvenliği, Range ihtiyacı az — klasik map genelde daha hızlı.

### sync.Pool

```go
var bufferPool = sync.Pool{
    New: func() any {
        return new(bytes.Buffer)
    },
}

func process(data []byte) {
    buf := bufferPool.Get().(*bytes.Buffer)
    buf.Reset()
    defer bufferPool.Put(buf)

    buf.Write(data)
    // ...
}
```

Pool'daki nesneler **her an GC ile silinebilir** — kalıcı state tutma.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-8/main.go` oluştur.
2. `Once` ile lazy config yükleme; 20 goroutine çağırsın — init bir kez.
3. `sync.Map` ile session store simülasyonu.
4. `Pool` ile `bytes.Buffer` yeniden kullan; `testing.AllocsPerRun` ile allocation karşılaştır (opsiyonel).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Once.Do içinde panic | Once bir daha çalışmaz — dikkat |
| sync.Map'i her yerde map yerine | Çoğu durumda map+Mutex daha iyi |
| Pool'dan alınan nesneyi Put etmemek | leak + GC baskısı |
| Pool'da büyük/kalıcı state | Reset et; Pool geçici nesne içindir |
| Once'i kopyalamak | Pointer veya paket seviyesi |

---

## 6. Mini Quiz

**S1:** `once.Do(f)` ikinci çağrıda `f` çalışır mı?  
**S2:** sync.Map neden `any` key/value kullanır?  
**S3:** Pool'daki nesne neden "kaybolabilir"?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; `f` yalnızca ilk başarılı çağrıda bir kez çalışır.  
**C2:** Generic olmayan tarihsel API; tip assertion gerekir.  
**C3:** GC pool'u temizleyebilir; kalıcılık garantisi yoktur.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- HTTP middleware: `sync.Once` ile rate limiter bir kez init.
- Request ID → timestamp mapping için `sync.Map`.
- JSON response buffer'ları için `sync.Pool`.
- Commit: `ders 1.6.8: once-map-pool`

---

## Sonraki Ders

→ [Ders 1.6.9 — context.Context — iptal, deadline, timeout, değer taşıma](06-09-context-context-iptal-deadline-timeout-deger-tasima.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
