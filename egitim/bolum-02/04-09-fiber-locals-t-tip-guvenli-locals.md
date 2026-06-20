# Ders 2.4.9 — fiber.Locals[T] — tip güvenli locals

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.8

---

## 1. Bu Nedir?

`c.Locals(key, val)` istek kapsamında veri taşır. `fiber.Locals[T](c, key)` generic okuma ile tip assertion hatasını azaltır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Middleware → handler veri aktarımında `any` + type assertion kırılganlık yaratır.
Generic locals okuma compile-time hedef tipi netleştirir.

---

## 3. Nasıl Yapılır?

```go
type User struct{ ID int; Role string }

app.Use(func(c fiber.Ctx) error {
    c.Locals("user", User{ID: 1, Role: "admin"})
    return c.Next()
})

app.Get("/me", func(c fiber.Ctx) error {
    user, ok := fiber.Locals[User](c, "user")
    if !ok {
        return fiber.NewError(fiber.StatusUnauthorized, "oturum yok")
    }
    return c.JSON(user)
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
mkdir alistirmalar/ders-2-4-9 -Force
cd alistirmalar/ders-2-4-9
go mod init ders-2-4-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tip güvenli locals** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals anahtarını string sabit yerine dağınık kullanmak | Merkezi const key tanımla |
| Pointer yerine value kopyalayıp beklenmedik mutate | Gerekirse pointer locals kullan |

---

## 6. Mini Quiz

**S1:** Locals ne kadar yaşar?

**S2:** Generic okuma avantajı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek HTTP isteği boyunca
**C2:** Tip güvenli, assertion azaltır

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Auth middleware `Locals[User]` set etsin; role bazlı `/admin` route'u yaz.

---

## Sonraki Ders

→ [Ders 2.4.10 — Response formatları](04-10-response-sendstring-sendbytes-json-xml-cbor-msgpack.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
