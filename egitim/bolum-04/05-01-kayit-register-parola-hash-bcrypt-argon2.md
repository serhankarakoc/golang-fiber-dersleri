# Ders 4.5.1 — Kayıt (register) — parola hash (bcrypt/argon2)

🔴 **Seviye:** İleri  
**Süre:** 40 dk  
**Ön koşul:** 4.4.7

---

## 1. Bu Nedir?

Parola **asla düz metin** saklanmaz. **bcrypt** veya **argon2** ile hash'lenir.

TaskFlow register akışı:
1. Email + password al
2. Validate
3. bcrypt hash
4. DB'ye password_hash kaydet
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

DB sızıntısında düz parola felaket. bcrypt yavaş hash ile brute-force zorlaşır. argon2 modern alternatif (memory-hard).

---

## 3. Nasıl Yapılır?

```go
import "golang.org/x/crypto/bcrypt"

const bcryptCost = 12

func HashPassword(password string) (string, error) {
    b, err := bcrypt.GenerateFromPassword([]byte(password), bcryptCost)
    return string(b), err
}

func CheckPassword(hash, password string) error {
    return bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))
}

// internal/service/auth_service.go
func (s *AuthService) Register(ctx context.Context, email, password, name string) (*User, error) {
    if len(password) < 8 {
        return nil, ErrWeakPassword
    }
    hash, err := HashPassword(password)
    if err != nil {
        return nil, err
    }
    return s.userRepo.Create(ctx, &User{Email: email, Name: name, PasswordHash: hash})
}

// Handler — password asla loglanmaz
func (h *AuthHandler) Register(c fiber.Ctx) error {
    var req struct {
        Email    string `json:"email"`
        Password string `json:"password"`
        Name     string `json:"name"`
    }
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Register(c.Context(), req.Email, req.Password, req.Name)
    if errors.Is(err, service.ErrEmailTaken) {
        return fiber.NewError(fiber.StatusConflict, "email kullanımda")
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(sanitizeUser(user)))
}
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
mkdir alistirmalar/ders-4-5-1 -Force
cd alistirmalar/ders-4-5-1
go mod init ders-4-5-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **parola hash (bcrypt/argon2)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Parolayı DB'ye plain kaydetmek | bcrypt/argon2 hash |
| Düşük bcrypt cost | En az 10-12 |
| Password response'da | Asla döndürme |
| MD5/SHA1 ile parola hash | bcrypt veya argon2 kullan |

---

## 6. Mini Quiz

**S1:** bcrypt neden yavaş?

**S2:** Cost parametresi?

**S3:** argon2 avantajı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Brute-force maliyetini artırır
**C2:** Work factor; yüksek = daha güvenli
**C3:** Memory-hard; GPU saldırısına direnç

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Register + email unique + password policy (min 8, 1 rakam). Integration test: başarılı kayıt ve duplicate email.

---

## Sonraki Ders

→ [Ders 4.5.2 — Login JWT](05-02-giris-login-jwt-token-uretimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
