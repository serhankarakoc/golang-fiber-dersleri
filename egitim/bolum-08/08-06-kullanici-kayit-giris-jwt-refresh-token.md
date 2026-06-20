# Ders 8.6 — Kullanıcı Kayıt/Giriş (JWT + Refresh Token)

🏆 **Seviye:** Uzman  
**Süre:** ~75 dakika  
**Ön koşul:** Ders 8.5

---

## 1. Bu Nedir?

**JWT (JSON Web Token)**, kimlik bilgisini imzalı JSON olarak taşır. TaskFlow'da iki token kullanıyoruz:

| Token | Ömür | Kullanım |
|-------|------|----------|
| **Access** | 15 dk | Her API isteğinde `Authorization: Bearer` |
| **Refresh** | 7 gün | Access süresi dolunca yeni access almak için |

Akış:

```
Kayıt → hash(password) → DB
Giriş → bcrypt verify → access + refresh üret → refresh DB'ye hash olarak kaydet
İstek → middleware access doğrula → handler
Yenile → refresh doğrula → yeni access (+ opsiyonel refresh rotation)
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- **Stateless API:** Her istekte DB'ye session sormak gerekmez (access JWT ile)
- **Güvenlik:** Access kısa ömürlü; çalınsa kısa süre geçerli
- **Refresh rotation:** Refresh token tek kullanımlık yapılarak çalınma riski azalır
- **Mobil/SPA uyumu:** Cookie yerine header tabanlı auth

---

## 3. Nasıl Yapılır?

### Domain tipleri

```go
// internal/domain/user.go
type User struct {
    ID           uuid.UUID
    Email        string
    PasswordHash string
    Name         string
    CreatedAt    time.Time
}

type RegisterInput struct {
    Email    string `json:"email"`
    Password string `json:"password"`
    Name     string `json:"name"`
}

type LoginInput struct {
    Email    string `json:"email"`
    Password string `json:"password"`
}

type TokenPair struct {
    AccessToken  string `json:"access_token"`
    RefreshToken string `json:"refresh_token"`
    ExpiresIn    int    `json:"expires_in"`
}
```

### Auth service

```go
// internal/service/auth_service.go
package service

import (
    "context"
    "errors"
    "time"

    "github.com/golang-jwt/jwt/v5"
    "golang.org/x/crypto/bcrypt"
)

type AuthService struct {
    users    UserRepository
    tokens   RefreshTokenRepository
    jwtSecret []byte
    accessTTL  time.Duration
    refreshTTL time.Duration
}

func (s *AuthService) Register(ctx context.Context, in domain.RegisterInput) (*domain.User, error) {
    hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
    if err != nil {
        return nil, err
    }
    return s.users.Create(ctx, in.Email, string(hash), in.Name)
}

func (s *AuthService) Login(ctx context.Context, in domain.LoginInput) (*domain.TokenPair, error) {
    user, err := s.users.FindByEmail(ctx, in.Email)
    if err != nil {
        return nil, errors.New("geçersiz kimlik bilgileri")
    }
    if err := bcrypt.CompareHashAndPassword([]byte(user.PasswordHash), []byte(in.Password)); err != nil {
        return nil, errors.New("geçersiz kimlik bilgileri")
    }
    return s.issueTokens(ctx, user)
}

func (s *AuthService) issueTokens(ctx context.Context, user *domain.User) (*domain.TokenPair, error) {
    now := time.Now()
    claims := jwt.MapClaims{
        "sub":   user.ID.String(),
        "email": user.Email,
        "exp":   now.Add(s.accessTTL).Unix(),
        "iat":   now.Unix(),
    }
    access := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
    accessStr, err := access.SignedString(s.jwtSecret)
    if err != nil {
        return nil, err
    }

    refreshRaw := uuid.New().String() + uuid.New().String()
    refreshHash, _ := bcrypt.GenerateFromPassword([]byte(refreshRaw), bcrypt.DefaultCost)
    if err := s.tokens.Save(ctx, user.ID, string(refreshHash), now.Add(s.refreshTTL)); err != nil {
        return nil, err
    }

    return &domain.TokenPair{
        AccessToken:  accessStr,
        RefreshToken: refreshRaw,
        ExpiresIn:    int(s.accessTTL.Seconds()),
    }, nil
}
```

### Auth middleware

```go
// internal/middleware/auth.go
func Auth(secret []byte) fiber.Handler {
    return func(c fiber.Ctx) error {
        header := c.Get("Authorization")
        if !strings.HasPrefix(header, "Bearer ") {
            return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")
        }
        tokenStr := strings.TrimPrefix(header, "Bearer ")
        token, err := jwt.Parse(tokenStr, func(t *jwt.Token) (any, error) {
            if t.Method != jwt.SigningMethodHS256 {
                return nil, fmt.Errorf("beklenmeyen imza yöntemi")
            }
            return secret, nil
        })
        if err != nil || !token.Valid {
            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz token")
        }
        claims := token.Claims.(jwt.MapClaims)
        c.Locals("userID", claims["sub"])
        c.Locals("email", claims["email"])
        return c.Next()
    }
}
```

### Handler

```go
// internal/handler/auth_handler.go
func (h *AuthHandler) Register(c fiber.Ctx) error {
    var in domain.RegisterInput
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }
    if len(in.Password) < 8 {
        return fiber.NewError(fiber.StatusBadRequest, "şifre en az 8 karakter")
    }
    user, err := h.auth.Register(c.Context(), in)
    if err != nil {
        if errors.Is(err, domain.ErrEmailTaken) {
            return fiber.NewError(fiber.StatusConflict, "email kullanımda")
        }
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(fiber.Map{
        "id": user.ID, "email": user.Email, "name": user.Name,
    })
}

func (h *AuthHandler) Login(c fiber.Ctx) error {
    var in domain.LoginInput
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }
    tokens, err := h.auth.Login(c.Context(), in)
    if err != nil {
        return fiber.NewError(fiber.StatusUnauthorized, "geçersiz kimlik bilgileri")
    }
    return c.JSON(tokens)
}
```

### Route kaydı

```go
auth := api.Group("/auth")
auth.Post("/register", authHandler.Register)
auth.Post("/login", authHandler.Login)
auth.Post("/refresh", authHandler.Refresh)

protected := api.Group("", middleware.Auth(cfg.JWT.Secret))
protected.Get("/me", authHandler.Me)
```

### Test isteği

```powershell
# Kayıt
curl -X POST http://localhost:3000/api/v1/auth/register `
  -H "Content-Type: application/json" `
  -d '{"email":"ali@test.com","password":"sifre123","name":"Ali"}'

# Giriş
curl -X POST http://localhost:3000/api/v1/auth/login `
  -H "Content-Type: application/json" `
  -d '{"email":"ali@test.com","password":"sifre123"}'
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Kayıt + giriş akışını curl ile tamamla.
2. Yanlış şifre → 401 al.
3. Access token ile `GET /api/v1/me` → 200.
4. Token olmadan `GET /api/v1/me` → 401.
5. Süresi dolmuş token simüle et (kısa `JWT_ACCESS_TTL=1s`).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Şifreyi düz metin saklamak | bcrypt hash |
| Refresh token'ı düz metin DB'de | Hash'leyerek sakla |
| JWT secret'ı kısa | Min 32 karakter |
| Login'de "email yok" / "şifre yanlış" ayrımı | Her ikisi için aynı mesaj (enumeration önleme) |
| `Authorization` header parse hatası | `Bearer ` prefix kontrolü |

---

## 6. Mini Quiz

**S1:** Access ve refresh token ömürleri neden farklı?

**S2:** Refresh token neden hash'lenerek saklanır?

**S3:** Login hata mesajı neden genel tutulur?

**S4:** `c.Locals("userID")` ne işe yarar?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Access sık kullanılır, kısa ömürlü olmalı; refresh nadiren, uzun ömürlü.

**C2:** DB sızıntısında token doğrudan kullanılamaz.

**C3:** Email enumeration saldırısını önler.

**C4:** Sonraki handler/middleware'de kimlik bilgisini taşır.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

1. Register, Login, Refresh, Me endpoint'leri
2. bcrypt + JWT implementasyonu
3. Auth middleware
4. En az 3 test: başarılı login, yanlış şifre, korumalı route 401

Commit: `feat: JWT auth with refresh tokens (ders 8.6)`

---

## Sonraki Ders

→ [Ders 8.7 — RBAC — admin, member, viewer rolleri](08-07-rbac-admin-member-viewer-rolleri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
