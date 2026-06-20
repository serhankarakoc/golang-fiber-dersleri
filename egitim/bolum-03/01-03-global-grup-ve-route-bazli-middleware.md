# Ders 3.1.3 — Global, grup ve route bazlı middleware

🟢 **Seviye** | **Süre:** ~30 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.2

---

## 1. Bu Nedir?

Middleware üç seviyede uygulanabilir:

| Seviye | API | Kapsam |
|--------|-----|--------|
| **Global** | `app.Use(mw)` | Tüm route'lar |
| **Grup** | `app.Group("/api", mw)` | Prefix altındaki route'lar |
| **Route** | `app.Get("/x", mw, handler)` | Tek endpoint |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tüm endpoint'lere logger koyarsın; admin paneline ekstra auth koyarsın; tek bir upload route'una boyut limiti koyarsın — **gereksiz tekrar olmadan** hedefli koruma sağlarsın.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New()

app.Use(func(c fiber.Ctx) error { // global
    log.Println("[global]", c.Path())
    return c.Next()
})

api := app.Group("/api", func(c fiber.Ctx) error { // grup
    c.Locals("scope", "api")
    return c.Next()
})

api.Get("/public", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"scope": c.Locals("scope")})
})

app.Get("/admin", func(c fiber.Ctx) error { // route bazlı auth
    return c.Next()
}, func(c fiber.Ctx) error {
    return c.SendString("admin")
})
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
mkdir alistirmalar/ders-3-1-3 -Force
cd alistirmalar/ders-3-1-3
go mod init ders-3-1-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Global, grup ve route bazlı middleware** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Auth'u global yapıp public route'u unutmak | Public route'ları auth'suz grupta tut |
| Grup prefix'ini middleware'den sonra eklemek | `Group(prefix, mw...)` sırasını doğru kur |
| Route middleware sırasını ters koymak | Soldan sağa: mw → mw → handler |

---

## 6. Mini Quiz

**S1:** `app.Group` ne sağlar?
**S2:** Global middleware hangi route'lara uygulanır?
**S3:** Route bazlı middleware ne zaman kullanılır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Prefix + ortak middleware
**C2:** Kayıt sırasından sonraki tüm route'lara
**C3:** Tek endpoint'e özel kural gerektiğinde

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`/api/v1` (public) ve `/api/admin` (korumalı) olacak şekilde iki grup oluştur. Admin grubuna basit API key middleware ekle.

---

## Sonraki Ders

→ [Ders 3.1.4](01-04-middleware-siralamasi-neden-onemli-logger-auth-handler.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
