# Ders 5.1.1 — Fiber benchmark — `go test -bench`

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Bölüm 0–4; özellikle 1.10 (test) ve 2.1 (Fiber kurulum)

---

## 1. Bu Nedir?

**Benchmark**, bir kod parçasının ne kadar hızlı çalıştığını ölçen Go test türüdür. `testing.B` ile yazılır; `go test -bench=.` komutu saniye başına işlem sayısını (`ns/op`) raporlar.

Fiber uygulamalarında benchmark genelde `app.Test()` ile HTTP isteği simüle ederek handler throughput'unu ölçer. Bu, "tahmin" değil **ölçüm** üretir.

Analoji: Bisikleti modifiye etmeden önce pistte kronometre tutmak gibidir — hangi parçanın gerçekten hız kazandırdığını ancak böyle görürsün.

---

## 2. Neden Lazım?

Performans iddiası benchmark olmadan boştur. Şunlar için kritiktir:

- Handler değişikliğinden önce/sonra regresyon yakalamak
- `Immutable`, middleware zinciri, JSON serileştirme gibi ayarların maliyetini karşılaştırmak
- CI'da eşik koyarak yavaşlamayı erken fark etmek

> Ölçmeden optimize edemezsin — önce rakam, sonra karar.

---

## 3. Nasıl Yapılır?

### Benchmark dosyası

`handlers_bench_test.go`:

```go
package main

import (
    "net/http/httptest"
    "strings"
    "testing"

    "github.com/gofiber/fiber/v3"
)

func BenchmarkHealthPlain(b *testing.B) {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })

    req := httptest.NewRequest("GET", "/health", nil)
    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        if _, err := app.Test(req); err != nil {
            b.Fatal(err)
        }
    }
}

func BenchmarkHealthJSON(b *testing.B) {
    app := fiber.New()
    app.Get("/api/user", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "id":   42,
            "name": "Ayşe",
            "role": "admin",
        })
    })

    req := httptest.NewRequest("GET", "/api/user", nil)
    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        if _, err := app.Test(req); err != nil {
            b.Fatal(err)
        }
    }
}
```

### Çalıştırma

```bash
go test -bench=. -benchmem -count=3 ./...
go test -bench=BenchmarkHealth -benchtime=5s ./...
```

Çıktı örneği:

```
BenchmarkHealthPlain-8    500000    2841 ns/op    1024 B/op    12 allocs/op
```

| Sütun | Anlam |
|-------|-------|
| `ns/op` | İstek başına nanosaniye (düşük = hızlı) |
| `B/op` | İşlem başına byte tahsisi |
| `allocs/op` | Heap allocation sayısı |

### Karşılaştırmalı benchmark

```go
func BenchmarkImmutableCompare(b *testing.B) {
    run := func(immutable bool) {
        app := fiber.New(fiber.Config{Immutable: immutable})
        app.Post("/echo", func(c fiber.Ctx) error {
            body := c.Body()
            _ = body
            return c.SendStatus(204)
        })
        req := httptest.NewRequest("POST", "/echo", strings.NewReader(`{"x":1}`))
        req.Header.Set("Content-Type", "application/json")
        b.ResetTimer()
        for i := 0; i < b.N; i++ {
            _, _ = app.Test(req)
        }
    }

    b.Run("immutable=false", func(b *testing.B) { run(false) })
    b.Run("immutable=true", func(b *testing.B) { run(true) })
}
```

### CI entegrasyonu ipucu

```bash
go test -bench=. -benchmem -count=5 ./... | tee bench.txt
# benchstat (golang.org/x/perf/cmd/benchstat) ile branch karşılaştırması
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Yukarıdaki benchmark'ları projene ekle ve `go test -bench=. -benchmem` çalıştır.
2. `Immutable: true/false` ile `allocs/op` farkını not al.
3. Sonuçları `notlarim/5.1.1-benchmark.md` dosyasına tablo halinde yaz.
4. En yavaş benchmark'ı tek satırlık hipotezle açıkla (ör. JSON alloc).
5. `-count=3` ile tekrar çalıştır; sonuçların tutarlı olup olmadığını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `b.N` döngüsü dışında `app.Test` çağırmak | Setup döngü dışında; ölçüm `ResetTimer` sonrası |
| Tek çalıştırma ile karar vermek | `-count=3` veya daha fazla tekrar |
| Prod middleware'i benchmark'ta unutmak | Gerçek zinciri taklit et |
| Sadece `ns/op` bakmak | `-benchmem` ile alloc izle |

---

## 6. Mini Quiz

**S1:** `b.ReportAllocs()` ne işe yarar?

**S2:** Fiber benchmark'ta HTTP nasıl simüle edilir?

**S3:** `benchmem` bayrağı ne ekler?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İşlem başına bellek tahsis istatistiği üretir
**C2:** `app.Test(httptest.NewRequest(...))` ile
**C3:** `B/op` ve `allocs/op` sütunlarını çıktıya ekler

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Aynı endpoint için **plain text**, **JSON** ve **middleware'li** (ör. compress) üç benchmark yaz. En hızlı ve en yavaş olanı yüzde farkıyla raporla.

---

## Sonraki Ders

→ [Ders 5.1.2 — `pprof` middleware — CPU/memory analizi](05-01-02-pprof-middleware-cpu-memory-analizi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
