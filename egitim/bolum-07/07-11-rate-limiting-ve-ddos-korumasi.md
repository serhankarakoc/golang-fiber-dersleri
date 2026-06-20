# Ders 7.11 — Rate Limiting ve DDoS Koruması

🟡 **Seviye:** Orta–İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 7.8

---

## 1. Bu Nedir?

**Rate limiting**, belirli sürede izin verilen istek sayısını sınırlar. **DDoS koruması** ise kötü niyetli trafik selini birden çok katmanda engeller.

Koruma katmanları:

```
Internet → CDN/WAF → Ingress rate limit → Fiber middleware → Service
           (Cloudflare)  (nginx)           (limiter)         (business logic)
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Brute force login: 1000 deneme/saniye
- API scraping: sunucu maliyeti patlar
- Slowloris: bağlantı havuzunu tüketir
- Competitor DDoS: servis kesintisi

Fiber API'niz tek başına DDoS'u durduramaz; **katmanlı savunma** şart.

---

## 3. Nasıl Yapılır?

### Fiber limiter middleware

```powershell
go get github.com/gofiber/fiber/v3/middleware/limiter
```

```go
import "github.com/gofiber/fiber/v3/middleware/limiter"

app.Use(limiter.New(limiter.Config{
    Max:        100,              // 100 istek
    Expiration: 1 * time.Minute,  // dakikada
    KeyGenerator: func(c fiber.Ctx) string {
        // IP bazlı (proxy arkasında X-Forwarded-For)
        return c.IP()
    },
    LimitReached: func(c fiber.Ctx) error {
        return c.Status(fiber.StatusTooManyRequests).JSON(fiber.Map{
            "error": "rate limit aşıldı",
            "retry_after": 60,
        })
    },
    Storage: redisStorage, // dağıtık limit için Redis
}))
```

### Redis-backed distributed limiter

```go
import "github.com/gofiber/storage/redis/v3"

storage := redis.New(redis.Config{
    Host:     os.Getenv("REDIS_HOST"),
    Port:     6379,
    Database: 1,
})

app.Use(limiter.New(limiter.Config{
    Max:        60,
    Expiration: 1 * time.Minute,
    Storage:    storage,
    KeyGenerator: func(c fiber.Ctx) string {
        userID := c.Locals("user_id")
        if userID != nil {
            return fmt.Sprintf("user:%v", userID)
        }
        return "ip:" + c.IP()
    },
}))
```

### Endpoint bazlı limit

```go
authGroup := app.Group("/auth")
authGroup.Use(limiter.New(limiter.Config{
    Max:        5,
    Expiration: 15 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return "login:" + c.IP()
    },
}))
authGroup.Post("/login", authHandler.Login)
```

### Nginx Ingress rate limit

```yaml
metadata:
  annotations:
    nginx.ingress.kubernetes.io/limit-rps: "50"
    nginx.ingress.kubernetes.io/limit-burst-multiplier: "3"
    nginx.ingress.kubernetes.io/limit-connections: "20"
```

### Cloudflare (edge)

```
Security → WAF → Rate limiting rule
  IF path starts with /api/
  AND requests > 1000 per minute
  THEN block
```

### Timeout ve body limit (DDoS helper)

```go
app.Use(func(c fiber.Ctx) error {
    c.Set("X-Content-Type-Options", "nosniff")
    return c.Next()
})

app := fiber.New(fiber.Config{
    ReadTimeout:  10 * time.Second,
    WriteTimeout: 10 * time.Second,
    BodyLimit:    4 * 1024 * 1024, // 4 MB
    Concurrency:  256 * 1024,
})
```

### IP allowlist / blocklist

```go
var blockedIPs = sync.Map{} // admin panelden yönet

func IPFilter() fiber.Handler {
    return func(c fiber.Ctx) error {
        ip := c.IP()
        if _, blocked := blockedIPs.Load(ip); blocked {
            return c.Status(fiber.StatusForbidden).SendString("blocked")
        }
        return c.Next()
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Limiter middleware ekleyin; 101. istekte 429 alın.
2. Redis storage ile iki pod'da aynı limiti doğrulayın.
3. Login endpoint'ine 6 deneme → block test edin.
4. Notları `notlarim/7.11.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sadece app-level limit | CDN/WAF/Ingress katmanı ekle |
| Proxy arkasında yanlış IP | `TrustedProxies` + X-Forwarded-For |
| In-memory limit multi-pod | Redis storage |
| 429 body'siz | Retry-After header |
| Rate limit auth endpoint'te yok | En sıkı limit login'de |

---

## 6. Mini Quiz

**S1:** 429 status code ne anlama gelir?  
**S2:** Dağıtık rate limit neden Redis gerektirir?  
**S3:** WAF ne yapar?  
**S4:** `BodyLimit` DDoS'a nasıl yardım eder?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Too Many Requests — rate limit aşıldı.  
**C2:** Her pod kendi sayacını tutar; Redis merkezi sayaç sağlar.  
**C3:** Web Application Firewall — kötü trafik pattern'lerini edge'de filtreler.  
**C4:** Dev payload ile bellek tüketimini sınırlar.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** 3 katmanlı koruma: Cloudflare rule (dokümante), Ingress limit, Fiber Redis limiter. Load test: limit sonrası 429 oranı raporu.

---

## Sonraki Ders

→ [Ders 7.12 — OWASP API Security Top 10 checklist](07-12-owasp-api-security-top-10-checklist.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
