# Ders 2.4.25 — NewWithCustomCtx — özel context sınıfı

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.4.24

---

## 1. Bu Nedir?

`fiber.NewWithCustomCtx` ile kendi `Ctx` implementasyonunu kullanırsın; ek alan/metod ekleyerek domain-specific API oluşturabilirsin.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Büyük projelerde tekrar eden helper'ları custom Ctx'e taşımak okunabilirliği artırır.
Test double ve mock Ctx ile birim test kolaylaşır.

---

## 3. Nasıl Yapılır?

```go
type AppCtx struct {
    fiber.DefaultCtx
    Tenant string
}

func (c *AppCtx) TenantID() string { return c.Tenant }

func newAppCtx(app *fiber.App) fiber.Ctx {
    return &AppCtx{DefaultCtx: *fiber.NewDefaultCtx(app)}
}

func main() {
    app := fiber.NewWithCustomCtx(newAppCtx)
    app.Use(func(c fiber.Ctx) error {
        if ac, ok := c.(*AppCtx); ok {
            ac.Tenant = c.Get("X-Tenant")
        }
        return c.Next()
    })
    app.Get("/tenant", func(c fiber.Ctx) error {
        ac := c.(*AppCtx)
        return c.JSON(fiber.Map{"tenant": ac.TenantID()})
    })
    app.Listen(":3000")
}
```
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
mkdir alistirmalar/ders-2-4-25 -Force
cd alistirmalar/ders-2-4-25
go mod init ders-2-4-25
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **özel context sınıfı** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Type assertion panik riskini yok saymak | Ok form veya interface helper kullan |
| DefaultCtx embed etmemek | Tüm fiber.Ctx metodları için embed gerekli |

---

## 6. Mini Quiz

**S1:** NewWithCustomCtx ne alır?

**S2:** Neden embed DefaultCtx?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Custom Ctx factory fonksiyonu
**C2:** Standart API'yi yeniden yazmamak için

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Custom Ctx'e `User()` ve `RequestID()` helper'ları ekle; middleware ile doldur.

---

## Sonraki Ders

→ [Ders 2.4.26 — IP ve protokol bilgisi](04-26-is-ip-ips-hostname-protocol-secure-xhr.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
