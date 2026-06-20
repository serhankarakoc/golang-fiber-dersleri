# Ders 2.4.8 — Generic helpers: fiber.Params[T], fiber.Query[T], fiber.Get[T], fiber.Convert

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.7

---

## 1. Bu Nedir?

Fiber v3 generic yardımcılarla string parse tekrarını azaltır: `Params[T]`, `Query[T]`, `Get[T]` header okur, `Convert` tip dönüşümü yapar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Manuel `strconv.Atoi` her handler'da hata üretir; generic API tutarlı parse + zero value davranışı sunar.

---

## 3. Nasıl Yapılır?

```go
app.Get("/items/:id", func(c fiber.Ctx) error {
    id, err := fiber.Params[int](c, "id")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "gecersiz id")
    }
    page := fiber.Query[int](c, "page", 1)
    limit := fiber.Query[int](c, "limit", 20)
    return c.JSON(fiber.Map{"id": id, "page": page, "limit": limit})
})

// Convert örneği
n, err := fiber.Convert[int]("42")
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-4-8 -Force
cd alistirmalar/ders-2-4-8
go mod init ders-2-4-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Generic helpers: fiber.Params[T], fiber.Query[T], fiber.Get[T], fiber.Convert** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Parse hatasını yok saymak | `Params[T]` error dönüşünü kontrol et |
| Varsayılan query için manuel if zinciri | `Query[T](c, "page", 1)` kullan |

---

## 6. Mini Quiz

**S1:** Route param int parse?

**S2:** `Convert` ne yapar?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `fiber.Params[int](c, "id")`
**C2:** String'den hedef tipe güvenli dönüşüm

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

UUID constraint'li route'ta `Params[string]` yerine custom validation ekle; hatalı UUID'de 400 dön.

---

## Sonraki Ders

→ [Ders 2.4.9 — fiber.Locals[T]](04-09-fiber-locals-t-tip-guvenli-locals.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
