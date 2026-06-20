# Ders 2.3.17 — Handler uyumluluğu tablosu (17 handler tipi)

🟢 **Seviye:** Başlangıç  
**Süre:** 45 dk  
**Ön koşul:** 2.3.16

---

## 1. Bu Nedir?

Fiber v3, route kaydında `handler any` kabul eder; `adapter.go` içindeki `toFiberHandler` fonksiyonu **17 farklı imzayı** otomatik dönüştürür.

Resmi case tablosu (`adapter.go` yorumlarıyla uyumlu):

| Case | Handler imzası | Grup |
|---:|---|---|
| 1 | `func(fiber.Ctx) error` | Fiber-native (kanonik) |
| 2 | `func(fiber.Ctx)` | Fiber-native (error yok sayılır) |
| 3 | `func(fiber.Req, fiber.Res) error` | Express tarzı |
| 4 | `func(fiber.Req, fiber.Res)` | Express tarzı |
| 5 | `func(fiber.Req, fiber.Res, func() error) error` | Express + next |
| 6 | `func(fiber.Req, fiber.Res, func() error)` | Express + next |
| 7 | `func(fiber.Req, fiber.Res, func()) error` | Express + next |
| 8 | `func(fiber.Req, fiber.Res, func())` | Express + next |
| 9 | `func(fiber.Req, fiber.Res, func(error))` | Express + next(err) |
| 10 | `func(fiber.Req, fiber.Res, func(error)) error` | Express + next(err) |
| 11 | `func(fiber.Req, fiber.Res, func(error) error)` | Express + next(err) |
| 12 | `func(fiber.Req, fiber.Res, func(error) error) error` | Express + next(err) |
| 13 | `http.HandlerFunc` | net/http (fasthttpadaptor) |
| 14 | `http.Handler` | net/http (fasthttpadaptor) |
| 15 | `func(http.ResponseWriter, *http.Request)` | net/http (fasthttpadaptor) |
| 16 | `fasthttp.RequestHandler` | fasthttp yerel |
| 17 | `func(*fasthttp.RequestCtx) error` | fasthttp + error dönüşü |

Her route metoduna (`Get`, `Post`, `Use`…) verdiğin handler argümanları bağımsız olarak bu tiplerden biri olabilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Hangi handler stilini hangi katmanda kullanacağını bilirsen migration ve entegrasyon daha güvenli olur.
Case 1 en düşük maliyetli yoldur; case 13–15 adaptör sarmalayıcı ekler; case 16–17 doğrudan fasthttp semantiğine döner.

---

## 3. Nasıl Yapılır?

```go
package main

import (
    "net/http"

    "github.com/gofiber/fiber/v3"
    "github.com/valyala/fasthttp"
)

func main() {
    app := fiber.New()

    // Case 1 — kanonik Fiber v3
    app.Get("/c1", func(c fiber.Ctx) error {
        return c.SendString("case 1")
    })

    // Case 2 — error döndürmez
    app.Get("/c2", func(c fiber.Ctx) {
        _ = c.SendString("case 2")
    })

    // Case 13 — http.HandlerFunc
    app.Get("/c13", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.WriteHeader(http.StatusOK)
        _, _ = w.Write([]byte("case 13"))
    }))

    // Case 16 — fasthttp.RequestHandler
    app.Get("/c16", fasthttp.RequestHandler(func(ctx *fasthttp.RequestCtx) {
        ctx.SetStatusCode(fasthttp.StatusOK)
        ctx.SetBodyString("case 16")
    }))

    app.Listen(":3000")
}
```

**Performans notu:** Sıcak path'lerde case 1 tercih et; adaptör katmanı (13–15) ek allocation ekleyebilir.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-3-17 -Force
cd alistirmalar/ders-2-3-17
go mod init ders-2-3-17
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Handler uyumluluğu tablosu (17 handler tipi)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her yerde reflection fallback'e güvenmek | Mümkünse native fiber imzayı tercih et |
| Adapter maliyetini ölçmeden kritik path'e koymak | Latency benchmark ile doğrula |

---

## 6. Mini Quiz

**S1:** En güvenli varsayılan handler tipi hangisi?

**S2:** 17 case tablosu neyi anlatır?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `func(c fiber.Ctx) error`
**C2:** Fiber'ın kabul ettiği handler uyumluluk yüzeyini

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Projendeki handler'ları sınıflandır: native, adapter, legacy. Her sınıf için iyileştirme planı yaz.

---

## Sonraki Ders

→ [Ders 2.3.18 — net/http ve fasthttp](03-18-net-http-ve-fasthttp-handler-destegi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
