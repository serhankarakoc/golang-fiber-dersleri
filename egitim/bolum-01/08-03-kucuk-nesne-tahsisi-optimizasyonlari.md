# Ders 1.8.3 — Küçük nesne tahsisi optimizasyonları

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

Go programları sürekli **küçük nesneler** tahsis eder: struct pointer'ları, kısa string'ler, küçük slice header'ları, map entry'leri. Go 1.26, bu küçük allocation'ların yönetimini (small object allocator) iyileştirdi.

Analoji: Depoda her paket için ayrı raf açmak yerine, **hazır kutular** (size class) kullanırsın. 16 B, 32 B, 64 B gibi standart boyutlarda hızlı dağıtım yapılır.

```
Küçük nesne (< ~32 KB)  →  size class havuzlarından hızlı tahsis
Büyük nesne             →  doğrudan heap'ten ayrı blok
```

Green Tea GC ile birlikte küçük nesne allocator güncellemeleri, API handler'larındaki geçici struct/slice üretiminde ölçülebilir kazanç sağlar.

---

## 2. Neden Lazım?

Tipik Fiber handler:

```go
func handler(c fiber.Ctx) error {
    item := &Item{ID: 1, Name: "test"} // küçük heap allocation
    tags := []string{"a", "b"}        // slice header + string'ler
    return c.JSON(fiber.Map{"item": item, "tags": tags})
}
```

Her istek birkaç küçük allocation yapar. Saniyede 5000 istek = saniyede on binlerce küçük nesne. Allocator verimliliği doğrudan throughput'a yansır.

| Optimizasyon alanı | Etki |
|--------------------|------|
| Size class eşleştirme | Daha az internal fragmentation |
| Cache-friendly layout | CPU cache miss azalır |
| GC ile entegrasyon | Küçük nesne sweep daha hızlı |

---

## 3. Nasıl Yapılır?

### Allocation profili ile ölçme

```go
package main

import (
    "fmt"
    "runtime"
    "sync"
)

type Event struct {
    ID   int64
    Type string
    Meta [4]byte // küçük inline alan
}

func createEvents(n int) []*Event {
    out := make([]*Event, n)
    for i := range out {
        out[i] = &Event{ID: int64(i), Type: "click"}
    }
    return out
}

func main() {
    var m1, m2 runtime.MemStats
    runtime.ReadMemStats(&m1)

    _ = createEvents(100_000)

    runtime.ReadMemStats(&m2)
    fmt.Printf("Heap artışı: %d KB\n", (m2.HeapAlloc-m1.HeapAlloc)/1024)
    fmt.Printf("Mallocs: %d\n", m2.Mallocs-m1.Mallocs)
}
```

### Stack'e kaçırma (escape analysis)

```go
// Heap'e kaçar — pointer döndürülüyor
func newOnHeap() *Event {
    e := Event{ID: 1}
    return &e
}

// Stack'te kalabilir — değer döndürülüyor
func newOnStack() Event {
    return Event{ID: 1}
}
```

```powershell
go build -gcflags="-m" .
```

Çıktıda `moved to heap` satırları hangi değişkenlerin heap'e kaçtığını gösterir.

### sync.Pool ile tekrar kullanım

```go
var eventPool = sync.Pool{
    New: func() any {
        return &Event{}
    },
}

func getEvent() *Event {
    e := eventPool.Get().(*Event)
    e.ID = 0
    e.Type = ""
    return e
}

func putEvent(e *Event) {
    eventPool.Put(e)
}
```

Küçük nesneleri pool'lamak allocator baskısını azaltır — ama önce profil al, körü körüne pool ekleme.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Basit struct allocation benchmark'u yaz; `-benchmem` ile `allocs/op` değerini kaydet.
2. `go build -gcflags="-m"` ile handler'daki escape noktalarını bul.
3. Pointer yerine value döndüren versiyonu benchmark'la karşılaştır.
4. `go test -memprofile=mem.out -bench=.` ile pprof allocation profili al.
5. En çok allocation yapan 3 satırı not al ve optimize et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Her struct için `sync.Pool` | Sadece sıcak yolda (hot path) ve profil destekliyorsa |
| Escape analysis'i görmezden gelmek | `-gcflags="-m"` ile ölç, sonra karar ver |
| Büyük slice'ı "küçük nesne" sanmak | >32 KB allocation farklı yol izler |
| String concatenation ile allocation patlatmak | `strings.Builder` kullan |
| Interface boxing'i unutmak | Küçük değerler interface'e geçince heap allocation olabilir |

---

## 6. Mini Quiz

**S1:** Go'da küçük nesne allocator ne işe yarar?

**S2:** `go build -gcflags="-m"` ne gösterir?

**S3:** `sync.Pool` ne zaman mantıklıdır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Standart boyut sınıflarından hızlı bellek tahsisi; fragmentation ve GC yükünü azaltır.

**C2:** Escape analysis sonuçları — hangi değişkenlerin stack yerine heap'e taşındığını.

**C3:** Aynı tip nesnenin sık allocate/free edildiği sıcak yollarda, profil bunu doğruladığında.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber CRUD handler'ında `Item` struct'ı kullan.

- `-gcflags="-m"` ile kaç heap allocation olduğunu say.
- Value semantics versiyonu yaz; allocation farkını benchmark'la.
- pprof allocation profilinden top 3 fonksiyonu ekran görüntüsü veya metin olarak kaydet.

**Başarı kriteri:** Escape analysis çıktısını okuyup en az bir allocation'ı kaldırabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.4 — cgo overhead %30 azalma](08-04-cgo-overhead-30-azalma.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
