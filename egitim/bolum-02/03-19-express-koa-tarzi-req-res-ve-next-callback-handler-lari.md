# Ders 2.3.19 — Express/Koa tarzı req/res ve next callback handler'ları

🟢 **Seviye:** Başlangıç  
**Süre:** 40 dk  
**Ön koşul:** 2.3.18

---

## 1. Bu Nedir?

Fiber v3, adapter mekanizmasıyla Express/Koa tarzı `req`, `res`, `next` akışına benzer kalıpları da taşıyabilir.
Bu ders modülün kapanış dersi olarak "uyumluluk + doğru sınırlar" konusunu toplar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Node.js geçmişi olan ekiplerde geçiş maliyeti düşer; fakat native fiber stiline evrim planı şarttır.

---

## 3. Nasıl Yapılır?

```go
type Req struct{ Path string }
type Res struct{ Status int }
type Next func(error)

func expressLike(req *Req, res *Res, next Next) {
    if req.Path == "" {
        next(errors.New("bos path"))
        return
    }
    res.Status = 200
    next(nil)
}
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
mkdir alistirmalar/ders-2-3-19 -Force
cd alistirmalar/ders-2-3-19
go mod init ders-2-3-19
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Express/Koa tarzı req/res ve next callback handler'ları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Express alışkanlığını birebir taşımak | Fiber'ın native akışını hedefle |
| `next(err)` benzeri hataları merkezi ErrorHandler'a bağlamamak | Hata akışını tekleştir |

---

## 6. Mini Quiz

**S1:** Express/Koa tarzı destek neyi kolaylaştırır?

**S2:** Uzun vadede hedef stil ne olmalı?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Aşamalı kültürel ve teknik geçişi
**C2:** Native Fiber v3 handler/middleware stili

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Kapanış görevi: Legacy Express benzeri bir akışı Fiber native'e dönüştür; kararlarını 1 sayfalık teknik notla açıkla.

---

## Sonraki Ders

→ [Modül 2.4 — Context API](04-01-ctx-arayuzu-ve-defaultctx.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
