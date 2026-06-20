# Ders 3.1.1 — Middleware kavramı — "araya giren fonksiyon" analojisi

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.1 | **Ön koşul:** Bölüm 2 (Fiber temelleri)

---

## 1. Bu Nedir?

**Middleware**, HTTP isteği ile route handler arasına yerleşen fonksiyondur.

Günlük hayat analojisi:

> Havaalanında uçuştan önce **güvenlik → bilet kontrol → kapı** sırası vardır.  
> Her istasyon bir middleware gibidir; yolcu (istek) sonraki adıma ancak o istasyondan geçince devam eder.

Fiber v3'te middleware imzası:

```go
func(c fiber.Ctx) error {
    // istek öncesi iş
    err := c.Next() // sonraki middleware veya handler
    // istek sonrası iş
    return err
}
```

---

## 2. Neden Lazım?

Loglama, panic kurtarma, kimlik doğrulama ve CORS gibi **çapraz kesen** ihtiyaçları her handler'a kopyalamak yerine tek yerde toplarsın.

Middleware olmadan:
- Her endpoint'te aynı auth kodu tekrarlanır
- Panic bir endpoint'i tüm sunucuyu düşürür
- İstek izleme (request ID) tutarsız kalır

---

## 3. Nasıl Yapılır?

```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
)

func RequestTimer() fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        log.Printf("%s %s → %v", c.Method(), c.Path(), time.Since(start))
        return err
    }
}

func main() {
    app := fiber.New()
    app.Use(RequestTimer()) // global middleware
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba")
    })
    log.Fatal(app.Listen(":3000"))
}
```

**Akış:** İstek → Middleware₁ → Middleware₂ → Handler → (geri dönüş) → Middleware₂ → Middleware₁ → Yanıt.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-1-1 -Force
cd alistirmalar/ders-3-1-1
go mod init ders-3-1-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **"araya giren fonksiyon" analojisi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Handler'dan önce `c.Next()` çağırmamak | Middleware zincirini kırmadan `return c.Next()` kullan |
| Middleware'i route'tan sonra tanımlamak | `app.Use()` ve route kayıtlarının sırasına dikkat et |
| v2 imzası `*fiber.Ctx` kullanmak | v3'te `fiber.Ctx` interface ve `error` dönüşü zorunlu |

---

## 6. Mini Quiz

**S1:** Middleware ne zaman çalışır?
**S2:** `c.Next()` ne yapar?
**S3:** Middleware neden handler'dan ayrıdır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Handler'dan önce (ve `c.Next()` sonrası isteğe bağlı olarak sonra)
**C2:** Zincirdeki bir sonraki middleware veya handler'a geçer
**C3:** Tekrar kullanılabilir çapraz kesen mantık için

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

3 middleware'lik zincir çiz (Logger → Auth → Handler). Kağıda hangisinin ne zaman çalıştığını ok ile göster.

---

## Sonraki Ders

→ [Ders 3.1.2](01-02-c-next-zinciri-devam-ettir.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
