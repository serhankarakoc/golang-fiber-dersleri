# Ders 6.12 — Benchmark Test — Handler Performansı

🔴 **Seviye:** İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 6.1, 6.3

---

## 1. Bu Nedir?

**Benchmark test**, kodun ne kadar hızlı çalıştığını ölçer. Go'da `testing.B` ile yazılır:

```go
func BenchmarkXxx(b *testing.B) { ... }
```

```powershell
go test -bench=. -benchmem ./internal/handler/...
```

Çıktı:

```
BenchmarkGetUser-8    50000    28456 ns/op    4096 B/op    12 allocs/op
                      ↑iter    ↑süre          ↑bellek      ↑alloc sayısı
```

Fiber handler benchmark'ları, routing + middleware + serialization maliyetini ölçer.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Regresyon: "Bu PR handler'ı %40 yavaşlattı"
- Allocator baskısı: GC pause → latency spike
- Middleware karşılaştırması: JSON vs msgpack
- Kapasite planlama: ns/op → RPS tahmini

Ölçmeden optimize etmek tahmindir.

---

## 3. Nasıl Yapılır?

### Basit handler benchmark

```go
// internal/handler/user_handler_bench_test.go
package handler_test

func BenchmarkGetUser(b *testing.B) {
    app := setupBenchApp()
    req := httptest.NewRequest("GET", "/users/1", nil)
    req.Header.Set("Authorization", "Bearer bench-token")

    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        resp, err := app.Test(req, fiber.TestConfig{Timeout: 0})
        if err != nil {
            b.Fatal(err)
        }
        io.Copy(io.Discard, resp.Body)
        resp.Body.Close()
    }
}
```

### JSON serialization benchmark

```go
func BenchmarkJSONResponse(b *testing.B) {
    users := generateUsers(100)
    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        _, err := json.Marshal(users)
        if err != nil {
            b.Fatal(err)
        }
    }
}
```

### Karşılaştırmalı benchmark — middleware

```go
func BenchmarkWithVsWithoutLogger(b *testing.B) {
    b.Run("with_logger", func(b *testing.B) {
        app := fiber.New()
        app.Use(logger.New())
        app.Get("/", func(c fiber.Ctx) error { return c.SendString("ok") })
        benchRoute(b, app)
    })
    b.Run("without_logger", func(b *testing.B) {
        app := fiber.New()
        app.Get("/", func(c fiber.Ctx) error { return c.SendString("ok") })
        benchRoute(b, app)
    })
}

func benchRoute(b *testing.B, app *fiber.App) {
    req := httptest.NewRequest("GET", "/", nil)
    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        resp, _ := app.Test(req)
        resp.Body.Close()
    }
}
```

### benchstat ile karşılaştırma

```powershell
go install golang.org/x/perf/cmd/benchstat@latest

go test -bench=BenchmarkGetUser -count=5 ./... > old.txt
# kod değişikliği
go test -bench=BenchmarkGetUser -count=5 ./... > new.txt
benchstat old.txt new.txt
```

### CPU profili ile benchmark

```powershell
go test -bench=BenchmarkGetUser -cpuprofile=cpu.prof ./internal/handler/...
go tool pprof cpu.prof
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. En çok çağrılan handler'ınız için benchmark yazın.
2. `-benchmem` ile alloc sayısını inceleyin.
3. Bir optimizasyon yapın (ör. struct pointer → value); benchstat ile karşılaştırın.
4. Notları `notlarim/6.12.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Setup benchmark loop içinde | `b.ResetTimer()` öncesi setup |
| Gerçek DB benchmark'ta | Mock/in-memory kullan |
| Tek koşum yeterli sanmak | `-count=5` + benchstat |
| `-race` ile benchmark | Ayrı koş; race bench'i bozar |
| `b.N` çok küçükken ölçüm | `b.RunParallel` büyük handler'larda |

### Paralel benchmark

```go
func BenchmarkHandlerParallel(b *testing.B) {
    app := setupBenchApp()
    b.RunParallel(func(pb *testing.PB) {
        for pb.Next() {
            resp, _ := app.Test(httptest.NewRequest("GET", "/health", nil))
            resp.Body.Close()
        }
    })
}
```

---

## 6. Mini Quiz

**S1:** `b.ResetTimer()` ne zaman çağrılır?  
**S2:** `ns/op` ne anlama gelir?  
**S3:** `-benchmem` ek bilgi verir?  
**S4:** Benchmark'ta neden gerçek DB kullanılmaz?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Setup bittikten sonra, ölçüm loop'u öncesi; setup süresi ölçüme karışmasın.  
**C2:** Her iterasyon başına nanosaniye — ortalama işlem süresi.  
**C3:** Evet; `B/op` (byte) ve `allocs/op` (heap allocation) gösterir.  
**C4:** DB gürültüsü handler performansını maskeler; tekrarlanabilirlik düşer.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** 3 handler benchmark + benchstat raporu. Hedef: JSON list endpoint'te alloc/op %20 azalt (sync.Pool veya prealloc slice). Sonuçları README'ye tablo olarak ekle.

---

## Sonraki Ders

→ [Ders 6.13 — `golangci-lint` yapılandırması](06-13-golangci-lint-yapilandirmasi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
