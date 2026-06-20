# Ders 1.6.7 — sync.Mutex ve sync.RWMutex — kilitleme

🔴 **Seviye:** Orta→İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

Birden fazla goroutine **aynı belleğe** yazdığında **data race** oluşur. **Mutex** (mutual exclusion) kritik bölgeyi kilitleyerek tek yazıcı garantiler:

```go
var mu sync.Mutex
var sayac int

mu.Lock()
sayac++ // kritik bolge
mu.Unlock()
```

**RWMutex** okuma-yazma ayrımı yapar:

```go
var rw sync.RWMutex

rw.RLock()   // coklu okuyucu
// oku...
rw.RUnlock()

rw.Lock()    // tek yazici
// yaz...
rw.Unlock()
```

Analoji: Mutex = tuvalet kilidi (biri girince kilit). RWMutex = kütüphane — çok okuyucu, tek editör.

---

## 2. Neden Lazım?

Channel her duruma uymaz. Paylaşımlı cache, global sayaç, connection pool gibi yapılar mutex ile korunur:

```go
// RACE — iki goroutine ayni anda sayac++
sayac++

// GUVENLI
mu.Lock()
sayac++
mu.Unlock()
```

Go race detector (`go run -race`) bu hataları yakalar.

---

## 3. Nasıl Yapılır?

### Mutex ile güvenli sayaç

```go
package main

import (
    "fmt"
    "sync"
)

type SafeCounter struct {
    mu    sync.Mutex
    value int
}

func (c *SafeCounter) Inc() {
    c.mu.Lock()
    defer c.mu.Unlock()
    c.value++
}

func (c *SafeCounter) Value() int {
    c.mu.Lock()
    defer c.mu.Unlock()
    return c.value
}

func main() {
    var c SafeCounter
    var wg sync.WaitGroup

    for i := 0; i < 1000; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            c.Inc()
        }()
    }
    wg.Wait()
    fmt.Println(c.Value()) // her zaman 1000
}
```

### defer Unlock — panic güvenliği

```go
mu.Lock()
defer mu.Unlock()
// panic olsa bile kilit acilir
```

### RWMutex — çok okuma, az yazma

```go
type Cache struct {
    rw   sync.RWMutex
    data map[string]string
}

func (c *Cache) Get(key string) (string, bool) {
    c.rw.RLock()
    defer c.rw.RUnlock()
    v, ok := c.data[key]
    return v, ok
}

func (c *Cache) Set(key, val string) {
    c.rw.Lock()
    defer c.rw.Unlock()
    c.data[key] = val
}
```

### Mutex vs channel

```
Paylasimli state koruma     →  Mutex (veya sync.Map)
Veri iletimi / pipeline     →  Channel
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-7/main.go` oluştur.
2. Mutex **olmadan** 1000 goroutine ile sayaç artır — sonuç < 1000 olabilir.
3. `go run -race .` ile race uyarısı al.
4. Mutex ekle; 1000 doğrula, race kaybolsun.
5. RWMutex'li basit cache yaz; 10 reader + 1 writer test et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Lock/unlock eşleşmemesi | `defer Unlock` |
| Mutex kopyalamak | Pointer veya struct içinde tut |
| Deadlock (A→B, B→A) | Kilit sırasını standardize et |
| Her okumada Lock | Sık okuma → RLock |
| Kritik bölgeyi çok geniş tutmak | Minimum kod kilitle |

---

## 6. Mini Quiz

**S1:** Data race nedir?  
**S2:** RWMutex'te RLock sırasında başka RLock alınabilir mi?  
**S3:** Mutex'i neden kopyalamamalısın?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İki goroutinein eşzamanlı bellek erişimi; en az biri yazıyorsa tanımsız davranış.  
**C2:** Evet; birden fazla okuyucu paralel okuyabilir.  
**C3:** Kopya ayrı kilit state'i taşır; koruma işe yaramaz.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Thread-safe `BankAccount`: `Deposit`, `Withdraw`, `Balance`.
- Withdraw yetersiz bakiyede hata dönsün (mutex içinde kontrol).
- `-race` ile test et.
- Commit: `ders 1.6.7: mutex-rwmutex`

---

## Sonraki Ders

→ [Ders 1.6.8 — sync.Once, sync.Map, sync.Pool](06-08-sync-once-sync-map-sync-pool.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
