# Ders 3.1.5 — Özel middleware yazma — adım adım

🟢 **Seviye** | **Süre:** ~35 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.4

---

## 1. Bu Nedir?

Hazır middleware yetmediğinde **factory fonksiyon** yazarsın:

```go
func MyMiddleware(cfg Config) fiber.Handler {
    return func(c fiber.Ctx) error {
        // ...
        return c.Next()
    }
}
```

Bu desen Fiber'ın kendi middleware'leriyle (`logger.New`, `recover.New`) aynıdır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tenant ID, feature flag, özel header doğrulama gibi **iş kuralları** hazır pakette yoktur. Özel middleware ile domain mantığını HTTP katmanına temiz eklersin.

---

## 3. Nasıl Yapılır?

```go
type TenantConfig struct {
    Header string
}

func Tenant(cfg TenantConfig) fiber.Handler {
    if cfg.Header == "" {
        cfg.Header = "X-Tenant-ID"
    }
    return func(c fiber.Ctx) error {
        tenant := c.Get(cfg.Header)
        if tenant == "" {
            return fiber.NewError(fiber.StatusBadRequest, "tenant gerekli")
        }
        c.Locals("tenant", tenant)
        return c.Next()
    }
}

// kullanım
app.Use(Tenant(TenantConfig{Header: "X-Tenant-ID"}))
app.Get("/", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"tenant": c.Locals("tenant")})
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-1-5 -Force
cd alistirmalar/ders-3-1-5
go mod init ders-3-1-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **adım adım** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Config varsayılanlarını atlamak | `configDefault` benzeri boş alanları doldur |
| Global state kullanmak | Her istek için `c.Locals` veya context kullan |
| Test etmeden prod'a almak | `app.Test()` ile middleware'i izole test et |

---

## 6. Mini Quiz

**S1:** Factory neden `fiber.Handler` döndürür?
**S2:** Config struct ne işe yarar?
**S3:** Hata ne zaman döndürülür?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Fiber `Use()` bu tipi bekler
**C2:** Middleware davranışını parametreleştirir
**C3:** Zinciri kesmek gerektiğinde `return err`

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Rate limit değil, **istek sayacı** middleware'i yaz: her path için `c.Locals` ile sayaç tut, response header'a `X-Count` ekle.

---

## Sonraki Ders

→ [Ders 3.1.6](01-06-middleware-den-veri-okuma-c-locals-pattern.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
