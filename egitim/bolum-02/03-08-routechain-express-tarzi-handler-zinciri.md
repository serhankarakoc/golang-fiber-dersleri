# Ders 2.3.8 — RouteChain — Express tarzı handler zinciri

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 2.3.7 (Constraint sistemi)

---

## 1. Bu Nedir?

**RouteChain**, aynı HTTP yolu için **adım adım handler zinciri** tanımlamanı sağlar. Express.js'teki `router.use()` + route handler deseninin Fiber v3 karşılığıdır.

```
İstek → validateCart → checkStock → createOrder → Yanıt
         (middleware)    (middleware)   (handler)
```

Günlük hayat analojisi:

> Havalimanı **güvenlik şeridi** gibidir: önce bilet kontrolü, sonra pasaport, sonra bagaj taraması. 
> Bir adım başarısız olursa yolcu (istek) uçağa (handler) binemez.

---

## 2. Neden Lazım?

Tek handler içine her şeyi yazmak:

```go
// Kötü: 80 satırlık tek fonksiyon
app.Post("/checkout", func(c fiber.Ctx) error {
    // validate...
    // auth...
    // stok...
    // sipariş...
})
```

RouteChain ile:

- Her adım **tek sorumluluk** taşır
- Adımlar **test edilebilir** ayrı fonksiyonlar olur
- Sıra **okunabilir** şekilde görünür

---

## 3. Nasıl Yapılır?

### Temel zincir

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
)

func validateCart(c fiber.Ctx) error {
    if c.Get("Content-Type") != "application/json" {
        return fiber.NewError(fiber.StatusBadRequest, "JSON body gerekli")
    }
    return c.Next()
}

func checkStock(c fiber.Ctx) error {
    // Örnek: stok yoksa zinciri kes
    sku := c.Query("sku")
    if sku == "OUT" {
        return fiber.NewError(fiber.StatusConflict, "stok yok")
    }
    return c.Next()
}

func createOrder(c fiber.Ctx) error {
    return c.Status(fiber.StatusCreated).JSON(fiber.Map{
        "orderId": "ORD-1001",
        "status":  "created",
    })
}

func main() {
    app := fiber.New()

    chain := app.RouteChain("/checkout")
    chain.Use(validateCart)
    chain.Use(checkStock)
    chain.Post("/", createOrder)

    log.Fatal(app.Listen(":3000"))
}
```

### Zincir kesildiğinde

`c.Next()` çağrılmazsa veya hata dönerse **sonraki adımlar çalışmaz**:

```go
func requireAuth(c fiber.Ctx) error {
    if c.Get("Authorization") == "" {
        return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")
    }
    return c.Next()
}
```

### RouteChain vs grup middleware

| | `app.Group().Use()` | `RouteChain` |
|---|---------------------|--------------|
| Kapsam | Prefix altındaki tüm route'lar | Tek path için özel akış |
| Okunabilirlik | Grup + route ayrı dosyalarda | Akış tek yerde lineer |
| Express benzerliği | Orta | Yüksek |

### Üretim ipuçları

- Sıra: **doğrulama → yetki → iş kuralı → handler**
- Zincir adımlarında ağır DB işlemi yapma; service katmanına delege et
- Hata mesajlarını tutarlı JSON envelope ile dön

### Test

```go
func TestCheckoutChainStopsOnStock(t *testing.T) {
    app := fiber.New()
    chain := app.RouteChain("/checkout")
    chain.Use(validateCart)
    chain.Use(checkStock)
    chain.Post("/", createOrder)

    req := httptest.NewRequest("POST", "/checkout?sku=OUT", nil)
    req.Header.Set("Content-Type", "application/json")
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != fiber.StatusConflict {
        t.Fatalf("beklenen 409, gelen %d", resp.StatusCode)
    }
}
```

---

## 4. Dene

### Adım 1 — Proje

```powershell
mkdir alistirmalar/ders-2-3-8 -Force
cd alistirmalar/ders-2-3-8
go mod init ders-2-3-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Zinciri çalıştır

1. Temel zincir kodunu `main.go`'ya kopyala.
2. `go run .` ile başlat.
3. Başarılı istek:

```powershell
curl -X POST "http://localhost:3000/checkout?sku=OK" -H "Content-Type: application/json"
```

4. Stok hatası:

```powershell
curl -X POST "http://localhost:3000/checkout?sku=OUT" -H "Content-Type: application/json"
```

`createOrder` çalışmamalı (409 Conflict).

### Adım 3 — Auth adımı ekle

`requireAuth` middleware'ini zincirin başına ekle; token olmadan 401 al.

### Adım 4 — Özet

Zincirde hangi adımda `Next()` unutulursa ne olur? 2 cümleyle yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Zincir sırasını rastgele belirlemek | Önce doğrulama, sonra yetki, sonra iş kuralı |
| Aynı sorumluluğu iki handler'da tekrarlamak | Tek sorumluluk; ortak kodu helper'a çıkar |
| `Next()` unutmak | Her middleware sonunda `return c.Next()` |
| Hata dönünce log yazmamak | Logger middleware zincirin en üstünde olsun |
| RouteChain'i global middleware sanmak | Sadece tanımlı path'e uygulanır |

---

## 6. Mini Quiz

**S1:** RouteChain'in Express'teki hangi desene benzediğini yaz.

**S2:** `checkStock` hata döndürürse `createOrder` çalışır mı?

**S3:** `RouteChain` ile `Group().Use()` arasındaki fark?

**S4:** Zincirde ilk middleware ne olmalı (genel kural)?

**S5:** Testte `sku=OUT` ile neden 409 bekleriz?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `router.use()` + route-specific handler zinciri.

**C2:** Hayır; akış kesilir.

**C3:** RouteChain tek path için lineer akış; Group prefix altındaki tüm route'lara uygulanır.

**C4:** Girdi doğrulama veya RequestID/Logger gibi hafif global adımlar.

**C5:** `checkStock` stok yoksa `StatusConflict` (409) döndürür.

</details>

---

## 7. Ödev

`/checkout` için 4 adımlı chain kur:

1. `validateCart` — Content-Type kontrolü  
2. `requireAuth` — Authorization header  
3. `checkStock` — sku query  
4. `createOrder` — JSON yanıt  

Her adım için ayrı `_test.go` dosyasında birim test yaz.

---

## Sonraki Ders

→ [Ders 2.3.9 — Route prefix encapsulation](03-09-route-prefix-encapsulation.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->
<!-- el-yazimi -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
