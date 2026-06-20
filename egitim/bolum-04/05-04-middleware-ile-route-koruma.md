# Ders 4.5.4 — Middleware ile route koruma

🔴 **Seviye:** İleri  
**Süre:** 35 dk  
**Ön koşul:** 4.5.3

---

## 1. Bu Nedir?

**Auth middleware**, `Authorization: Bearer` header'dan JWT parse eder, doğrular ve user bilgisini `c.Locals` ile handler'a taşır.

Korumalı route'lar bu middleware'den geçer.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her handler'da JWT parse tekrarı hatalı. Merkezi middleware tutarlı 401 ve claim extraction sağlar.

---

## 3. Nasıl Yapılır?

```go
// internal/middleware/auth.go
func JWTAuth(secret string) fiber.Handler {
    return func(c fiber.Ctx) error {
        auth := c.Get("Authorization")
        if !strings.HasPrefix(auth, "Bearer ") {
            return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")
        }
        tokenStr := strings.TrimPrefix(auth, "Bearer ")

        claims := &Claims{}
        token, err := jwt.ParseWithClaims(tokenStr, claims, func(t *jwt.Token) (interface{}, error) {
            if t.Method != jwt.SigningMethodHS256 {
                return nil, fmt.Errorf("unexpected method")
            }
            return []byte(secret), nil
        })
        if err != nil || !token.Valid {
            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz token")
        }

        c.Locals("user_id", claims.UserID)
        c.Locals("role", claims.Role)
        return c.Next()
    }
}

// router
v1 := app.Group("/v1")
auth := v1.Group("/auth")
auth.Post("/login", authH.Login)

protected := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))
protected.Get("/tasks", taskH.List)
protected.Post("/tasks", taskH.Create)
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
mkdir alistirmalar/ders-4-5-4 -Force
cd alistirmalar/ders-4-5-4
go mod init ders-4-5-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Middleware ile route koruma** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Secret'ı middleware'de hardcode | Config'ten geçir |
| Locals key tutarsız | user_id, role standart |
| Public route'a middleware global | Route group ile scope |
| Clock skew ignore | jwt.WithLeeway opsiyonel |

---

## 6. Mini Quiz

**S1:** Bearer prefix neden?

**S2:** c.Locals ne taşır?

**S3:** Middleware sırası?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** HTTP Authorization scheme standardı
**C2:** Request scope user_id, role
**C3:** Auth, rate limit, handler öncesi

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

OptionalAuth middleware: token varsa parse et, yoksa devam. Public list + private detail senaryosu.

---

## Sonraki Ders

→ [Ders 4.5.5 — RBAC](05-05-rol-tabanli-erisim-rbac-admin-user.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
