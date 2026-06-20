# Ders 2.1.8 — Listener — özel listener

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.1.7

---

## 1. Bu Nedir?

`app.Listener(...)`, hazır `Listen` yerine kendi `net.Listener` örneğini Fiber'a vermeni sağlar.
Bu sayede socket seviyesinde daha fazla kontrol alırsın.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Sıfır kesinti geçiş, özel ağ kuralları veya test senaryolarında custom listener şart olabilir.
Özellikle orchestrator entegrasyonlarında port/sock yönetimi önemlidir.

---

## 3. Nasıl Yapılır?

```go
package main

import (
    "log"
    "net"
    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/who", func(c fiber.Ctx) error { return c.SendString("custom listener") })

    ln, err := net.Listen("tcp", ":3000")
    if err != nil { log.Fatal(err) }
    log.Fatal(app.Listener(ln))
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
mkdir alistirmalar/ders-2-1-8 -Force
cd alistirmalar/ders-2-1-8
go mod init ders-2-1-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **özel listener** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Listener'ı kapatmayı unutarak test sızıntısı yaratmak | Test sonunda `Close` çağır |
| `Listen` ile `Listener`ı aynı anda kullanmak | Tek dinleme yolu seç |

---

## 6. Mini Quiz

**S1:** `app.Listener` hangi tip bekler?

**S2:** Ne zaman `Listen` yerine tercih edilir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `net.Listener`
**C2:** Socket düzeyi kontrol gerektiğinde

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Unix socket üstünden çalışan küçük demo oluştur ve reverse proxy'den geçerek çağır.

---

## Sonraki Ders

→ [Ders 2.1.9 — v2→v3 kırılmaları](01-09-v2-v3-kirilma-degisiklikleri.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
