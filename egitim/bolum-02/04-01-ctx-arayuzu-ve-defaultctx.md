# Ders 2.4.1 — Ctx arayüzü ve DefaultCtx

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.19

---

## 1. Bu Nedir?

Fiber v3'te her HTTP isteği `fiber.Ctx` **arayüzü** üzerinden yönetilir; varsayılan uygulama `DefaultCtx` struct'ı bu arayüzü karşılar.

**Benzetme:** `Ctx`, o anki misafirin kartı gibidir — kim geldi, ne istedi, ne cevap verildi hepsi bu kartta tutulur.

| Kavram | Rol |
|---|---|
| `fiber.Ctx` | İstek/yanıt API sözleşmesi |
| `DefaultCtx` | Standart uygulama |
| `c.App()` | İlgili `*fiber.App` referansı |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Handler'ları `Ctx` arayüzüne yazarsan test ve özelleştirme kolaylaşır.
`DefaultCtx`'in sınırlarını bilmeden `NewWithCustomCtx` gibi ileri konulara geçmek risklidir.

---

## 3. Nasıl Yapılır?

```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/ctx-info", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "method":  c.Method(),
            "path":    c.Path(),
            "app_nil": c.App() == nil,
        })
    })
    app.Listen(":3000")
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
mkdir alistirmalar/ders-2-4-1 -Force
cd alistirmalar/ders-2-4-1
go mod init ders-2-4-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Ctx arayüzü ve DefaultCtx** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| v2'deki `*fiber.Ctx` pointer imzasını kullanmak | v3'te değer arayüzü `fiber.Ctx` kullan |
| Ctx'i goroutine'e kopyalayıp sonradan kullanmak | Ctx yalnızca istek ömrü boyunca geçerlidir |

---

## 6. Mini Quiz

**S1:** Fiber v3'te handler imzası nasıldır?

**S2:** DefaultCtx ne işe yarar?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `func(c fiber.Ctx) error`
**C2:** `fiber.Ctx` arayüzünün varsayılan uygulamasıdır

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

`Ctx` arayüzünden en az 5 metodu (`Method`, `Path`, `IP`, `Hostname`, `Protocol`) kullanan bir debug endpoint yaz; her alanın ne anlattığını README'de açıkla.

---

## Sonraki Ders

→ [Ders 2.4.2 — context.Context entegrasyonu](04-02-context-context-entegrasyonu-c-context.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
