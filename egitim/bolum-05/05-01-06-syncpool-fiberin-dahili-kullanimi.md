# Ders 5.1.6 — `sync.Pool` — Fiber'ın dahili kullanımı

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.1.5; 2.5.10

---

## 1. Bu Nedir?

**sync.Pool**, geçici nesneleri yeniden kullanarak GC baskısını azaltan Go standard library yapısıdır. Fiber dahili olarak `Ctx`, buffer ve yardımcı struct'lar için pool kullanır.

Pool bir cache değildir — GC veya pool temizliğinde nesneler silinebilir. Amaç: **sık allocate/free** döngüsünde maliyeti düşürmek.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Yüksek QPS API'lerde allocation tail latency'yi şişirir. Fiber'ın pool kullanımını anlamak:

- Kendi handler'larında pool pattern uygulayabilirsin (2.5.10)
- Fiber upgrade sonrası alloc regresyonunu yorumlayabilirsin
- Pool'u yanlış kullanım (reset unutma) data leak yaratır

---

## 3. Nasıl Yapılır?

### Fiber dahili felsefe

Fiber fasthttp tabanlıdır; request/response buffer'ları pool'dan gelir. Sen de benzer pattern kullanabilirsin:

```go
var orderPool = sync.Pool{New: func() any {
    return new(CreateOrder)
}}

type CreateOrder struct {
    ProductID string `json:"product_id"`
    Qty       int    `json:"qty"`
}

app.Post("/orders", func(c fiber.Ctx) error {
    in := orderPool.Get().(*CreateOrder)
    defer func() {
        *in = CreateOrder{} // reset — kritik!
        orderPool.Put(in)
    }()
    if err := c.Bind().Body(in); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"ok": true, "product": in.ProductID})
})
```

### Pool kuralları

| Kural | Neden |
|-------|-------|
| Put öncesi zero value reset | Eski veri sızıntısı önlenir |
| Request scope dışına taşıma | Pool nesnesi başka istekte reuse edilir |
| Pool = kalıcı depo değil | Nesne kaybolabilir |

### Benchmark

```bash
go test -bench=BenchmarkOrder -benchmem ./...
# poolsuz vs pool'lu karşılaştır
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Aynı bind handler'ı pool'lu ve poolsuz yaz.
2. `go test -bench` ile `allocs/op` farkını ölç.
3. Reset unutarak kasıtlı bug oluştur — veri sızıntısını gözlemle.
4. pprof heap ile allocation azalışını doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Reset etmeden pool'a geri koymak | Struct'ı zero value'ya sıfırla |
| Pool pointer'ını goroutine'e taşımak | Request scope içinde kullan |
| Pool'u global cache sanmak | Geçici nesne reuse — kalıcı state değil |
| Her struct için körü körüne pool | Benchmark ile kazanç doğrula |

---

## 6. Mini Quiz

**S1:** sync.Pool ne sağlar?

**S2:** Put öncesi ne yapılmalı?

**S3:** Fiber neden pool kullanır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Geçici obje yeniden kullanımı, daha az allocation
**C2:** Struct reset / temizleme
**C3:** Request buffer ve ctx reuse ile GC baskısını azaltmak

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Bind + pool + validation pipeline için benchmark raporu hazırla; poolsuz ve pool'lu `allocs/op` tablosu ekle.

---

## Sonraki Ders

→ [Ders 5.1.7 — Buffered streaming — büyük dosya/yanıt](05-01-07-buffered-streaming-buyuk-dosya-yanit.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
