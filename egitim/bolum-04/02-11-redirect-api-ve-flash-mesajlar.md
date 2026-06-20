# Ders 4.2.11 — Redirect API ve flash mesajlar

🟡 **Seviye:** Orta  
**Süre:** 20 dk  
**Ön koşul:** 4.2.10

---

## 1. Bu Nedir?

Saf REST API'ler genelde JSON döner; **redirect** (302/303) ve **flash mesaj** daha çok server-rendered web içindir.

Yine de TaskFlow'da OAuth callback, eski URL yönlendirme veya hybrid (API + admin panel) senaryolarda gerekebilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

POST sonrası tarayıcıyı başka sayfaya yönlendirmek için 303 See Other kullanılır. Flash mesaj bir sonraki istekte gösterilecek geçici bildirimdir (session/cookie).

---

## 3. Nasıl Yapılır?

```go
// OAuth callback örneği
app.Get("/auth/callback", func(c fiber.Ctx) error {
    code := c.Query("code")
    token, err := exchangeCode(code)
    if err != nil {
        return c.Redirect().To("/login?error=oauth_failed")
    }
    c.Cookie(&fiber.Cookie{
        Name:     "tf_session",
        Value:    token,
        HTTPOnly: true,
        Secure:   true,
        SameSite: "Lax",
    })
    return c.Redirect().Status(fiber.StatusSeeOther).To("/dashboard")
})

// Flash (session store ile — 4.4.5)
session.Set("flash", "Görev oluşturuldu")
return c.Redirect().To("/tasks")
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
mkdir alistirmalar/ders-4-2-11 -Force
cd alistirmalar/ders-4-2-11
go mod init ders-4-2-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Redirect API ve flash mesajlar** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| API client'a HTML redirect | JSON API'de 201 + body yeterli |
| Flash'ı kalıcı cookie yapmak | Tek kullanımlık; okuyunca sil |
| Open redirect açığı | To() URL whitelist |
| POST redirect'te 302 | 303 See Other tercih et |

---

## 6. Mini Quiz

**S1:** 303 ne zaman?

**S2:** Flash mesaj nerede saklanır?

**S3:** TaskFlow REST API redirect kullanır mı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** POST sonrası GET'e yönlendirme
**C2:** Session veya imzalı cookie
**C3:** Genelde hayır; OAuth hariç

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

OAuth callback mock route yaz; başarılı/başarısız redirect senaryolarını test et.

---

## Sonraki Ders

→ [Ders 4.2.12 — Content negotiation](02-12-content-negotiation-ve-accept-header.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
