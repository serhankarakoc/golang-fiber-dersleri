# Ders 2.1.2 — Express.js benzeri API — route, middleware, handler zinciri

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** 2.1.1

---

## 1. Bu Nedir?

Fiber v3, Node.js/Express'e benzer bir akış sunar: route tanımlarsın, middleware eklersin, handler zinciriyle işi bitirirsin.

**Benzetme:** Havalimanı güvenlik hattı gibi; kimlik kontrolü, bagaj kontrolü, sonra kapı.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Ekipte JavaScript geçmişi olan geliştiriciler varsa onboarding süresi ciddi kısalır.
Middleware zinciri kod tekrarını azaltır ve policy'leri merkezileştirir.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New()

app.Use(func(c fiber.Ctx) error {
    c.Locals("request_id", "req-42")
    return c.Next()
})

app.Get("/orders/:id",
    func(c fiber.Ctx) error {
        if c.Params("id") == "0" {
            return c.Status(400).SendString("gecersiz id")
        }
        return c.Next()
    },
    func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"id": c.Params("id"), "rid": c.Locals("request_id")})
    },
)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-1-2 -Force
cd alistirmalar/ders-2-1-2
go mod init ders-2-1-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **route, middleware, handler zinciri** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Middleware içinde `return c.Next()` unutmak | Zinciri devam ettirmek için `Next` çağır |
| Her iş kuralını global middleware'e koymak | Scope'u route grubu seviyesinde tut |

---

## 6. Mini Quiz

**S1:** Handler zinciri niye faydalı?

**S2:** `c.Locals` en çok ne için kullanılır?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Sorumlulukları küçük adımlara bölüp tekrar kullanılabilirlik sağlar
**C2:** İstek boyunca geçici veri taşımak için

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`/payments/:id` için üç aşamalı zincir yaz: doğrulama, yetki, cevap. Hangi aşamanın nerede kesildiğini logla.

---

## Sonraki Ders

→ [Ders 2.1.3 — Fiber v3 mimarisi](01-03-fiber-v3-mimarisi-app-router-ctx-arayuzu.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
