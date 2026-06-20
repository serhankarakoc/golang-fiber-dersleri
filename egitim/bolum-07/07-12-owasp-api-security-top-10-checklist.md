# Ders 7.12 — OWASP API Security Top 10 Checklist

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Ön koşul:** Bölüm 4–5 (auth, validation)

---

## 1. Bu Nedir?

**OWASP API Security Top 10**, API'lerdeki en kritik güvenlik risklerini sıralar. Fiber Go API'nizi production'a almadan önce bu checklist'ten geçmelidir.

| # | Risk | Fiber/Go karşılığı |
|---|------|-------------------|
| API1 | Broken Object Level Authorization (BOLA) | Her kaynakta owner kontrolü |
| API2 | Broken Authentication | JWT/session güvenliği |
| API3 | Broken Object Property Level Authorization | Mass assignment koruması |
| API4 | Unrestricted Resource Consumption | Rate limit, pagination |
| API5 | Broken Function Level Authorization | RBAC middleware |
| API6 | Unrestricted Access to Sensitive Business Flows | Bot koruması, CAPTCHA |
| API7 | Server Side Request Forgery (SSRF) | URL validation |
| API8 | Security Misconfiguration | CORS, header, debug kapalı |
| API9 | Improper Inventory Management | API versioning, deprecated |
| API10 | Unsafe Consumption of APIs | External API response validate |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

API'ler veri sızıntısının %80+ kaynağıdır. Tek bir BOLA açığı:

```
GET /api/users/123/orders  →  Saldırgan ID'yi 124 yapar → başkasının siparişi
```

Checklist, pentest öncesi self-assessment sağlar.

---

## 3. Nasıl Yapılır?

### API1 — BOLA koruması

```go
func (h *OrderHandler) GetOrder(c fiber.Ctx) error {
    orderID, _ := c.ParamsInt("id")
    userID := c.Locals("user_id").(int64)

    order, err := h.svc.GetByID(c.Context(), int64(orderID))
    if err != nil {
        return handleError(c, err)
    }

    // KRİTİK: sahiplik kontrolü
    if order.UserID != userID {
        return c.Status(fiber.StatusForbidden).JSON(fiber.Map{
            "error": "erişim reddedildi",
        })
    }
    return c.JSON(order)
}
```

### API2 — Authentication

```go
// JWT: kısa expiry, refresh token rotation
// Şifre: bcrypt/argon2 — asla plain text
import "golang.org/x/crypto/bcrypt"

hash, _ := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)

// Token blacklist (logout)
func (h *AuthHandler) Logout(c fiber.Ctx) error {
    jti := c.Locals("jti").(string)
    h.tokenBlacklist.Add(c.Context(), jti, tokenExpiry)
    return c.SendStatus(fiber.StatusNoContent)
}
```

### API3 — Mass assignment

```go
type UpdateUserInput struct {
    Name  string `json:"name"`
    Email string `json:"email"`
    // Role YOK — client role gönderemez
}

type userModel struct {
    ID    int64  `json:"id"`
    Name  string `json:"name"`
    Email string `json:"email"`
    Role  string `json:"role,omitempty"` // admin only endpoint
}
```

### API4 — Resource consumption

```go
app.Use(limiter.New(...))  // Ders 7.11

func (h *ProductHandler) List(c fiber.Ctx) error {
    page := c.QueryInt("page", 1)
    limit := c.QueryInt("limit", 20)
    if limit > 100 {
        limit = 100 // max cap
    }
    // ...
}
```

### API5 — Function level authorization

```go
func RequireRole(roles ...string) fiber.Handler {
    allowed := make(map[string]bool)
    for _, r := range roles {
        allowed[r] = true
    }
    return func(c fiber.Ctx) error {
        role := c.Locals("role").(string)
        if !allowed[role] {
            return c.Status(fiber.StatusForbidden).JSON(fiber.Map{
                "error": "yetkisiz",
            })
        }
        return c.Next()
    }
}

admin := app.Group("/admin", authMiddleware, RequireRole("admin"))
```

### API7 — SSRF koruması

```go
func ValidateWebhookURL(raw string) error {
    u, err := url.Parse(raw)
    if err != nil {
        return err
    }
    if u.Scheme != "https" {
        return errors.New("sadece https")
    }
    ip := net.ParseIP(u.Hostname())
    if ip != nil && (ip.IsLoopback() || ip.IsPrivate()) {
        return errors.New("internal IP engellendi")
    }
    // DNS rebinding için resolve + kontrol
    return nil
}
```

### API8 — Security headers

```go
import "github.com/gofiber/fiber/v3/middleware/helmet"

app.Use(helmet.New(helmet.Config{
    ContentSecurityPolicy: "default-src 'self'",
    HSTSMaxAge:            31536000,
}))

// Production'da debug kapat
if cfg.Env == "production" {
    app.Settings().DisableStartupMessage = true
}
```

### API10 — External API güvenliği

```go
resp, err := http.Get(externalURL)
if err != nil {
    return err
}
defer resp.Body.Close()

// Response boyut limiti
limited := io.LimitReader(resp.Body, 1<<20) // 1 MB
var data ExternalResponse
if err := json.NewDecoder(limited).Decode(&data); err != nil {
    return err
}
// Schema validation
if data.ID == "" {
    return errors.New("invalid external response")
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. OWASP API Top 10 checklist'i projenize uygulayın (10 madde ✅/❌).
2. BOLA testi: başka kullanıcının kaynağına erişim deneyin → 403 almalı.
3. Mass assignment testi: `{"role":"admin"}` gönderin → ignore edilmeli.
4. Notları `notlarim/7.12.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | OWASP | Çözüm |
|------|-------|-------|
| IDOR | API1 | Owner check her endpoint |
| JWT secret zayıf | API2 | 32+ byte random |
| `json.Unmarshal` struct'a direkt | API3 | Input DTO ayrı |
| Pagination limitsiz | API4 | Max limit cap |
| Admin route auth'sız | API5 | RBAC middleware |

---

## 6. Mini Quiz

**S1:** BOLA/IDOR nedir?  
**S2:** Mass assignment riski nedir?  
**S3:** SSRF nedir?  
**S4:** API8'de en sık görülen misconfiguration?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Başka kullanıcının object ID'si ile yetkisiz erişim.  
**C2:** Client'ın gönderdiği alanların (role, is_admin) istenmeden yazılması.  
**C3:** Sunucunun saldırganın belirttiği internal URL'e istek yapması.  
**C4:** Debug açık, CORS `*`, default credential, gereksiz HTTP method.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** OWASP API Top 10 self-assessment Markdown tablosu. En az 3 ❌ bul ve düzelt. `gosec` scan temiz. Security header testi (securityheaders.com).

---

## Sonraki Ders

→ [Ders 7.13 — Go 1.26 post-quantum TLS](07-13-go-126-post-quantum-tls.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
