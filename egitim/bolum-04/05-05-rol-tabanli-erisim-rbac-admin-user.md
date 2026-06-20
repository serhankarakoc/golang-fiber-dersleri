# Ders 4.5.5 — Rol tabanlı erişim (RBAC) — admin/user

🔴 **Seviye:** İleri  
**Süre:** 35 dk  
**Ön koşul:** 4.5.4

---

## 1. Bu Nedir?

**RBAC**, kullanıcı **rolüne** göre erişim kontrolü. TaskFlow rolleri: `admin`, `user`.

Admin: tüm task/user yönetimi. User: kendi task'ları.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her authenticated user her şeye erişmemeli. Rol middleware ile endpoint bazlı yetki netleşir.

---

## 3. Nasıl Yapılır?

```go
// users.role kolonu: 'admin' | 'user'

func RequireRole(roles ...string) fiber.Handler {
    allowed := map[string]struct{}{}
    for _, r := range roles {
        allowed[r] = struct{}{}
    }
    return func(c fiber.Ctx) error {
        role, _ := c.Locals("role").(string)
        if _, ok := allowed[role]; !ok {
            return fiber.NewError(fiber.StatusForbidden, "yetki yok")
        }
        return c.Next()
    }
}

admin := v1.Group("", middleware.JWTAuth(cfg.JWTSecret), middleware.RequireRole("admin"))
admin.Get("/users", userH.List)
admin.Delete("/users/:id", userH.Delete)

user := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))
user.Get("/tasks", taskH.ListMine)
user.Post("/tasks", taskH.Create)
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
mkdir alistirmalar/ders-4-5-5 -Force
cd alistirmalar/ders-4-5-5
go mod init ders-4-5-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **admin/user** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Rol client'tan güvenmek | JWT imzalı claim veya DB |
| Tek mega-admin rolü | İleride granular permission |
| 403 vs 401 karışıklığı | Auth yok 401; rol yetersiz 403 |
| Default role belirsiz | Register'da user varsayılan |

---

## 6. Mini Quiz

**S1:** 401 vs 403?

**S2:** Rol nerede saklanır?

**S3:** RequireRole nasıl çalışır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** 401 kimlik yok; 403 rol yetkisiz
**C2:** users.role + JWT claim
**C3:** Locals role whitelist kontrol

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Seed admin kullanıcı; admin panel route'ları RBAC ile koru. Test: user vs admin matrix.

---

## Sonraki Ders

→ [Ders 4.5.6 — Kaynak bazlı yetki](05-06-kaynak-bazli-yetkilendirme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
