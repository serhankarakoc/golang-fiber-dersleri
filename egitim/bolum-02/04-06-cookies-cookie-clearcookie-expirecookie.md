# Ders 2.4.6 — Cookies, Cookie, ClearCookie, ExpireCookie

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.5

---

## 1. Bu Nedir?

Cookie okuma `Cookies()`/`Cookie(name)` ile; yazma `Cookie(fiber.Cookie{...})` ile yapılır. `ClearCookie` ve `ExpireCookie` silme/süre doldurma işlemlerini yönetir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Oturum, tercih ve CSRF token gibi durumlar cookie üzerinden taşınır.
Yanlış silme stratejisi istemcide hayalet cookie bırakır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/login", func(c fiber.Ctx) error {
    c.Cookie(&fiber.Cookie{
        Name:     "session",
        Value:    "abc123",
        HTTPOnly: true,
        Path:     "/",
        MaxAge:   3600,
    })
    return c.SendString("ok")
})

app.Post("/logout", func(c fiber.Ctx) error {
    c.ClearCookie("session")
    // veya: c.ExpireCookie("session")
    return c.SendStatus(204)
})

app.Get("/whoami", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"session": c.Cookies("session")})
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
mkdir alistirmalar/ders-2-4-6 -Force
cd alistirmalar/ders-2-4-6
go mod init ders-2-4-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Cookies, Cookie, ClearCookie, ExpireCookie** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Path/Domain uyumsuzluğu ile silme | Silme cookie'si oluştururken aynı Path/Domain kullan |
| HTTPOnly olmadan session cookie yazmak | XSS riskini azaltmak için HTTPOnly tercih et |

---

## 6. Mini Quiz

**S1:** Session cookie silmek için hangi metodlar?

**S2:** `Cookie()` struct'ında güvenlik alanı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `ClearCookie` veya `ExpireCookie`
**C2:** `HTTPOnly`, `Secure`, `SameSite`

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Login/logout akışı kur; cookie MaxAge, Path ve HTTPOnly ayarlarını dokümante et.

---

## Sonraki Ders

→ [Ders 2.4.7 — CHIPS ve Partitioned cookie](04-07-cookie-chips-partitioned-samesite-secure.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
