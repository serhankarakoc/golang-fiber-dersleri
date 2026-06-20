# Ders 5.1.5 — `Immutable` config — bellek kopyalama

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Ders 5.1.4; 2.1.6

---

## 1. Bu Nedir?

**Immutable**, Fiber'ın `Ctx` içindeki geçici buffer'ları (body, params, headers) güvenli kullanman için **kopyalama** stratejisi uygular. `fiber.Config{Immutable: true}` ile açılır.

Kapalıyken dönen slice'lar request buffer'ına referans olabilir; handler bittikten veya sonraki istek gelince **bozulabilir**. Immutable açıkken kopya döner — güvenli ama maliyetli.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Performans optimizasyonu ile doğruluk arasında trade-off:

- Body'yi goroutine'e taşıyorsan → Immutable veya explicit copy şart
- Benchmark'ta `allocs/op` artışı görürsün — bilinçli kabul
- Data race ve hayalet veri bug'larını önler

İleri seviyede: ne zaman açık, ne zaman kapalı — benchmark ile karar.

---

## 3. Nasıl Yapılır?

### Temel kullanım

```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo/:id", func(c fiber.Ctx) error {
    id := c.Params("id")      // güvenli kopya
    body := string(c.Body())  // kopyalanmış içerik
    return c.JSON(fiber.Map{"id": id, "len": len(body)})
})
```

### Async goroutine tuzağı

```go
// YANLIŞ — Immutable kapalıyken body bozulabilir
app.Post("/async-bad", func(c fiber.Ctx) error {
    body := c.Body()
    go func() {
        time.Sleep(time.Second)
        log.Println(string(body)) // hayalet veri riski
    }()
    return c.SendStatus(202)
})

// DOĞRU — Immutable true VEYA copy
app.Post("/async-good", func(c fiber.Ctx) error {
    body := append([]byte(nil), c.Body()...)
    go func(b []byte) {
        time.Sleep(time.Second)
        log.Println(string(b))
    }(body)
    return c.SendStatus(202)
})
```

### Benchmark karşılaştırması (5.1.1 ile birlikte)

```go
func BenchmarkBodyRead(b *testing.B) {
    for _, imm := range []bool{false, true} {
        b.Run(fmt.Sprintf("imm=%v", imm), func(b *testing.B) {
            app := fiber.New(fiber.Config{Immutable: imm})
            app.Post("/", func(c fiber.Ctx) error {
                _ = c.Body()
                return c.SendStatus(204)
            })
            req := httptest.NewRequest("POST", "/", strings.NewReader("payload"))
            b.ReportAllocs()
            for i := 0; i < b.N; i++ {
                _, _ = app.Test(req)
            }
        })
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `Immutable: false` ile body'yi goroutine'e taşı — bozulmayı gözlemle.
2. `Immutable: true` ile tekrarla — tutarlı çıktı al.
3. Benchmark ile alloc farkını ölç.
4. Hangi endpoint'lerde Immutable zorunlu olduğunu listele.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Body bytes'ını global slice'ta tutmak | Explicit copy veya Immutable |
| Immutable açınca maliyeti unutmak | Benchmark ile ölç |
| Tüm uygulamada körü körüne açmak | Riskli handler'lara odaklan |
| GetString/GetBytes yardımcılarını karıştırmak | 2.4.21 dersine bak |

---

## 6. Mini Quiz

**S1:** Immutable'ın temel amacı?

**S2:** Ne zaman özellikle gerekir?

**S3:** Performans etkisi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Geçici buffer referans riskini azaltmak
**C2:** Veriyi handler ömrü dışına taşıdığında
**C3:** Ek kopya → daha fazla allocation

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Aynı endpoint için immutable açık/kapalı iki profil; bellek, doğruluk ve RPS farklarını kısa raporla.

---

## Sonraki Ders

→ [Ders 5.1.6 — `sync.Pool` — Fiber'ın dahili kullanımı](05-01-06-syncpool-fiberin-dahili-kullanimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
