# Ders 4.5.8 — OAuth2 temelleri (opsiyonel)

🔴 **Seviye:** İleri  
**Süre:** 40 dk  
**Ön koşul:** 4.5.7

---

## 1. Bu Nedir?

**OAuth2**, kullanıcının parolasını üçüncü tarafa vermeden yetki devri sağlar. "Google ile giriş" TaskFlow'da OAuth2 authorization code flow ile yapılır.

Roller: Resource Owner (user), Client (TaskFlow), Authorization Server (Google), Resource Server (Google API).
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kendi auth + sosyal login birlikte olabilir. OAuth2 standardı güvenli redirect ve token exchange tanımlar.

---

## 3. Nasıl Yapılır?

```go
// Redirect kullanıcıyı Google'a
app.Get("/v1/auth/google", func(c fiber.Ctx) error {
    url := oauthConfig.AuthCodeURL(state, oauth2.AccessTypeOffline)
    return c.Redirect().To(url)
})

// Callback
app.Get("/v1/auth/google/callback", func(c fiber.Ctx) error {
    if c.Query("state") != expectedState {
        return fiber.NewError(fiber.StatusBadRequest, "invalid state")
    }
    code := c.Query("code")
    token, err := oauthConfig.Exchange(c.Context(), code)
    if err != nil {
        return err
    }
    // token.AccessToken ile user info al; local user oluştur/bul
    user, _ := fetchGoogleProfile(token.AccessToken)
    jwt, _ := authSvc.IssueForUser(user)
    return c.JSON(fiber.Map{"access_token": jwt})
})
```

`golang.org/x/oauth2` paketi kullanılır.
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
mkdir alistirmalar/ders-4-5-8 -Force
cd alistirmalar/ders-4-5-8
go mod init ders-4-5-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **OAuth2 temelleri (opsiyonel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| state parametresi yok | CSRF koruması zorunlu |
| Client secret frontend'de | Secret sadece backend |
| Redirect URI mismatch | Google console'da exact URI |
| OAuth token'ı JWT sanmak | Exchange sonrası kendi JWT üret |

---

## 6. Mini Quiz

**S1:** Authorization code flow?

**S2:** state neden?

**S3:** TaskFlow neden kendi JWT üretir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Code al → backend exchange → token
**C2:** CSRF koruması
**C3:** Unified auth tüm client'lar için

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Google OAuth mock veya sandbox ile login. Local user link: google_sub kolonu.

---

## Sonraki Ders

→ [Ders 4.6.1 — Multipart upload](06-01-multipart-upload-c-bind-ile-dosya.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
