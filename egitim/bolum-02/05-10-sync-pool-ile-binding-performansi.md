# Ders 2.5.10 — sync.Pool ile binding performansı

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.5.9

---

## 1. Bu Nedir?

Yüksek QPS endpoint'lerde struct allocation'ı `sync.Pool` ile azaltırsın; bind sonrası struct'ı resetleyip pool'a geri verirsin.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

GC baskısı latency tail'lerini şişirir.
Pool pattern Fiber'ın kendi pool felsefesiyle uyumludur — dikkatli kullanımda kazanç sağlar.

---

## 3. Nasıl Yapılır?

```go
var reqPool = sync.Pool{New: func() any {
    return new(CreateOrder)
}}

app.Post("/orders/fast", func(c fiber.Ctx) error {
    in := reqPool.Get().(*CreateOrder)
    defer func() {
        *in = CreateOrder{} // reset
        reqPool.Put(in)
    }()
    if err := c.Bind().Body(in); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"product_id": in.ProductID})
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-2-5-10 -Force
cd alistirmalar/ders-2-5-10
go mod init ders-2-5-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **sync.Pool ile binding performansı** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Reset etmeden pool'a geri koymak | Struct'ı zero value'ya sıfırla |
| Pool'dan alınan pointer'ı goroutine'e taşımak | Request scope içinde kullan |

---

## 6. Mini Quiz

**S1:** sync.Pool ne sağlar?

**S2:** Put öncesi ne yapılmalı?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Geçici obje yeniden kullanımı, daha az allocation
**C2:** Struct reset / temizleme

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Bind + pool + validation pipeline benchmark raporu hazırla.

---

## Sonraki Ders

→ [Ders 2.6.1 — app.State()](06-01-app-state-uygulama-geneli-durum.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
