# Ders 1.10.5 — go test -cover, -race, -bench

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

`go test` komutu bayraklarla test kapsamı, yarış koşulu (race) tespiti ve benchmark ölçümü yapar:

| Bayrak | Amaç |
|--------|------|
| `-cover` | Satır kapsamı yüzdesi |
| `-coverprofile=dosya.out` | Satır bazlı rapor |
| `-race` | Data race dedektörü |
| `-bench=.` | Benchmark fonksiyonlarını çalıştır |
| `-benchmem` | Benchmark'ta allocation raporu |
| `-count=N` | Test/benchmark'ı N kez tekrarla |

```bash
go test -cover ./...
go test -race ./...
go test -bench=. -benchmem ./pkg/
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out -o coverage.html
```

**Coverage (kapsam)**: Testlerin kod satırlarının yüzde kaçını çalıştırdığını gösterir. %100 hedef değil ama kritik paketlerde %80+ yaygın hedeftir.

**Race detector**: İki goroutine'in paylaşılan belleğe eşzamanlı yazması/okuması durumunda uyarı verir; `-race` ile test/build yapılır (yaklaşık 2–10× yavaş).

Analoji: `-cover` **harita** (hangi sokaklar gezildi), `-race` **güvenlik kamerası** (aynı anda iki kişi aynı kasaya uzandı mı), `-bench` **kronometre**.

---

## 2. Neden Lazım?

- **Cover**: Test yazmadığın dalları görürsün — `if err != nil` kolunun hiç çalışmadığını fark edersin.
- **Race**: Concurrency bug'ları üretimde nadir, testte `-race` ile yakalanabilir; Fiber handler + goroutine projelerinde şart sayılır.
- **Bench**: Optimizasyon öncesi/sonrası sayısal karşılaştırma; allocation (`allocs/op`) GC baskısını gösterir.

CI pipeline'larında genelde: `go test -race -coverprofile=... ./...` kombinasyonu kullanılır.

---

## 3. Nasıl Yapılır?

### Örnek paket

```go
// counter/counter.go
package counter

import "sync"

type Counter struct {
    mu sync.Mutex
    n  int
}

func (c *Counter) Inc() {
    c.mu.Lock()
    c.n++
    c.mu.Unlock()
}

func (c *Counter) Value() int {
    c.mu.Lock()
    defer c.mu.Unlock()
    return c.n
}

// HataliInc — race testi için (mutex yok)
type UnsafeCounter struct{ n int }

func (c *UnsafeCounter) Inc() { c.n++ }
func (c *UnsafeCounter) Value() int { return c.n }
```

### Test + benchmark

```go
// counter/counter_test.go
package counter

import "testing"

func TestCounter(t *testing.T) {
    c := &Counter{}
    c.Inc()
    c.Inc()
    if c.Value() != 2 {
        t.Fatalf("got %d want 2", c.Value())
    }
}

func TestUnsafeRace(t *testing.T) {
    c := &UnsafeCounter{}
    for i := 0; i < 100; i++ {
        go c.Inc()
    }
    _ = c.Value() // -race ile uyarı beklenir
}

func BenchmarkCounterInc(b *testing.B) {
    c := &Counter{}
    for b.Loop() {
        c.Inc()
    }
}
```

### Komutlar

```bash
# Kapsam
go test -cover ./counter/

# HTML rapor
go test -coverprofile=cov.out ./counter/
go tool cover -func=cov.out    # fonksiyon özeti
go tool cover -html=cov.out

# Race — UnsafeCounter testinde uyarı
go test -race -run TestUnsafeRace ./counter/

# Benchmark
go test -bench=BenchmarkCounterInc -benchmem ./counter/
```

### Benchmark çıktısı okuma

```
BenchmarkCounterInc-8   10000000   112 ns/op   0 B/op   0 allocs/op
```

- `-8`: `GOMAXPROCS`
- `112 ns/op`: operasyon başına nanosaniye
- `0 allocs/op`: heap allocation yok — iyi işaret
### Üretim ipuçları

- `Bind` hatalarını 422 ile dön; ham Go hata metnini kullanıcıya gösterme.
- Büyük body'lerde `BodyLimit` config ile koruma koy.
- Struct tag'lerinde `validate:` kurallarını handler'dan önce çalıştır.


---

## 4. Dene

1. `counter` paketini oluştur; mutex'li ve mutex'siz versiyonları yaz.
2. `go test -cover ./counter/` ile kapsam yüzdesini not al.
3. `TestUnsafeRace` ile `go test -race` çalıştır; race raporunu oku.
4. Mutex ekleyerek race'i gider; tekrar `-race` ile temiz geçtiğini doğrula.
5. İki farklı benchmark yaz; `-benchmem` ile allocation farkını karşılaştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Cover'a %100 takıntısı | Boilerplate ve main() kapsanmaz | Kritik iş mantığına odaklan |
| `-race` olmadan concurrent kod | Race prod'da patlar | CI'da `-race` zorunlu kıl |
| Benchmark'ta I/O | Gürültülü sonuç | CPU-bound döngü izole et |
| `-bench` ile tüm testleri yavaşlatma | Bench varsayılan kapalı | `-bench=.` açıkça ver |
| Cover profile'ı commit etmek | Gereksiz dosya | `.gitignore`'a ekle |

---

## 6. Mini Quiz

**S1:** `-coverprofile` ne üretir?  
**S2:** Race detector ne tür bug yakalar?  
**S3:** `allocs/op` yüksek olması ne anlama gelir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Satır bazlı kapsam verisi; `go tool cover` ile analiz edilir.  
**C2:** Eşzamanlı goroutine'lerin senkronizasyonsuz paylaşılan bellek erişimi.  
**C3:** Benchmark döngüsünde heap allocation; GC baskısı ve yavaşlama riski.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- En az %70 cover olan küçük bir `validator` paketi yaz; `-coverprofile` ile hangi satırların eksik kaldığını listele.
- Bilerek race'li kod yaz, düzelt, önce/sonra `-race` çıktısını kaydet.
- `B.Loop()` ile modern benchmark stiline geç (Go 1.24+).
- Commit mesajı: `ders 1.10.5: cover race bench ornekleri`

---

## Sonraki Ders

→ [Ders 1.10.6 — Test artifact desteği (Go 1.26)](10-06-test-artifact-destegi-go-1-26.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
