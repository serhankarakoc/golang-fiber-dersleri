# Ders 4.5.2 — Giriş (login) — JWT token üretimi

🔴 **Seviye:** İleri  
**Süre:** 40 dk  
**Ön koşul:** 4.5.1

---

## 1. Bu Nedir?

**JWT** (JSON Web Token), imzalı token ile stateless kimlik doğrulama sağlar.

TaskFlow login:
1. Email + password doğrula
2. Access JWT üret (kısa ömür: 15dk)
3. `{ access_token, token_type: "Bearer", expires_in }` döndür
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her istekte DB session lookup yavaş. JWT ile middleware sadece imzayı doğrular; microservice'e taşınabilir.

---

## 3. Nasıl Yapılır?

```go
import "github.com/golang-jwt/jwt/v5"

type Claims struct {
    UserID int64  `json:"user_id"`
    Role   string `json:"role"`
    jwt.RegisteredClaims
}

func (s *AuthService) Login(ctx context.Context, email, password string) (string, error) {
    user, err := s.userRepo.FindByEmail(ctx, email)
    if err != nil {
        return "", ErrInvalidCredentials
    }
    if err := CheckPassword(user.PasswordHash, password); err != nil {
        return "", ErrInvalidCredentials
    }
    claims := Claims{
        UserID: user.ID,
        Role:   user.Role,
        RegisteredClaims: jwt.RegisteredClaims{
            ExpiresAt: jwt.NewNumericDate(time.Now().Add(15 * time.Minute)),
            IssuedAt:  jwt.NewNumericDate(time.Now()),
            Issuer:    "taskflow",
        },
    }
    token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
    return token.SignedString([]byte(s.jwtSecret))
}

// Handler
func (h *AuthHandler) Login(c fiber.Ctx) error {
    // bind + validate
    token, err := h.svc.Login(c.Context(), req.Email, req.Password)
    if errors.Is(err, service.ErrInvalidCredentials) {
        return fiber.NewError(fiber.StatusUnauthorized, "geçersiz kimlik bilgileri")
    }
    return c.JSON(fiber.Map{
        "access_token": token,
        "token_type":   "Bearer",
        "expires_in":   900,
    })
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
mkdir alistirmalar/ders-4-5-2 -Force
cd alistirmalar/ders-4-5-2
go mod init ders-4-5-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **JWT token üretimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| JWT secret kısa/zayıf | 32+ karakter random |
| Sensitive data JWT payload'da | Minimal claims |
| Algorithm none attack | SigningMethodHS256 explicit |
| Invalid credentials ayrımı | Generic mesaj; user enumeration önle |

---

## 6. Mini Quiz

**S1:** Bearer token nasıl gönderilir?

**S2:** JWT imzası ne doğrular?

**S3:** expires_in birimi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Authorization: Bearer <token>
**C2:** Token değiştirilmediğini
**C3:** Saniye

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Login endpoint + JWT middleware iskeleti. Postman collection: register, login, protected route.

---

## Sonraki Ders

→ [Ders 4.5.3 — Refresh token](05-03-token-yenileme-refresh-token.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
