# Ders 2.4.18 — Locals / GetRespHeader / Set / Vary

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.17

---

## 1. Bu Nedir?

Yanıt header okuma `GetRespHeader`, yazma `Set`/`Append`, cache varyasyonu `Vary` ile yönetilir. Locals istek içi metadata taşır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Middleware zincirinde auth, locale, trace ID gibi veriler Locals ile taşınır.
CDN cache için doğru `Vary` header'ı stale içerik hatasını önler.

---

## 3. Nasıl Yapılır?

```go
app.Use(func(c fiber.Ctx) error {
    c.Locals("locale", "tr")
    return c.Next()
})

app.Get("/i18n", func(c fiber.Ctx) error {
    c.Vary("Accept-Language")
    loc, _ := fiber.Locals[string](c, "locale")
    c.Set("Content-Language", loc)
    return c.JSON(fiber.Map{
        "locale": loc,
        "vary":   c.GetRespHeader("Vary"),
    })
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
mkdir alistirmalar/ders-2-4-18 -Force
cd alistirmalar/ders-2-4-18
go mod init ders-2-4-18
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Locals / GetRespHeader / Set / Vary** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Vary eksikliği ile format negotiation | Accept/Accept-Language değişiyorsa Vary ekle |
| Locals'ı response sonrası okumak | Handler içinde, response yazmadan önce kullan |

---

## 6. Mini Quiz

**S1:** GetRespHeader ne için?

**S2:** Vary header amacı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Yazılmış yanıt header'ını okumak
**C2:** Cache'in hangi request header'lara duyarlı olduğunu belirtmek

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Compress + JSON/XML negotiation middleware yaz; gerekli Vary değerlerini listele.

---

## Sonraki Ders

→ [Ders 2.4.19 — FullPath ve BaseURL](04-19-fullpath-route-originalurl-baseurl.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
