# Ders 8.15 — Rate Limiting + Cache + CORS + CSRF

🏆 **Seviye:** Uzman  
**Süre:** ~65 dakika  
**Ön koşul:** Ders 8.6 (auth)

---

## 1. Bu Nedir?

Dört güvenlik/performans katmanı:

| Katman | Amaç | TaskFlow kullanımı |
|--------|------|-------------------|
| **Rate Limit** | DDoS/brute-force önleme | Login: 5/dk, API: 100/dk |
| **Cache** | Tekrarlayan okuma hızlandırma | Workspace listesi Redis'te |
| **CORS** | Cross-origin izin | SPA `localhost:5173` |
| **CSRF** | Cross-site istek sahteciliği | Cookie auth varsa; JWT'de opsiyonel |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Login endpoint brute-force hedefi
- Workspace listesi her istekte DB'ye gitmemeli
- Frontend farklı portta çalışırken CORS şart
- Production checklist'in olmazsa olmazları

---

## 3. Nasıl Yapılır?

### Rate Limit (Redis + fiber middleware)

```go
import "github.com/gofiber/fiber/v3/middleware/limiter"

app.Use(limiter.New(limiter.Config{
    Max:        100,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.IP()
    },
}))

// Login'e özel sıkı limit
auth.Post("/login", limiter.New(limiter.Config{
    Max:        5,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.IP() + ":login"
    },
}), authHandler.Login)
```

### Redis Cache

```go
// internal/cache/redis.go
type RedisCache struct {
    client *redis.Client
}

func (c *RedisCache) GetJSON(ctx context.Context, key string, dest any) error {
    val, err := c.client.Get(ctx, key).Result()
    if err == redis.Nil {
        return ErrCacheMiss
    }
    return json.Unmarshal([]byte(val), dest)
}

func (c *RedisCache) SetJSON(ctx context.Context, key string, val any, ttl time.Duration) error {
    data, _ := json.Marshal(val)
    return c.client.Set(ctx, key, data, ttl).Err()
}
```

### Cache-aside pattern

```go
func (s *WorkspaceService) ListForUser(ctx context.Context, userID uuid.UUID) ([]domain.Workspace, error) {
    key := "ws:list:" + userID.String()
    var cached []domain.Workspace
    if err := s.cache.GetJSON(ctx, key, &cached); err == nil {
        return cached, nil
    }

    list, err := s.repo.ListByMember(ctx, userID)
    if err != nil {
        return nil, err
    }
    _ = s.cache.SetJSON(ctx, key, list, 5*time.Minute)
    return list, nil
}

// Workspace create/update/delete'te cache invalidate
func (s *WorkspaceService) invalidateListCache(userID uuid.UUID) {
    s.cache.Delete(context.Background(), "ws:list:"+userID.String())
}
```

### CORS

```go
import "github.com/gofiber/fiber/v3/middleware/cors"

app.Use(cors.New(cors.Config{
    AllowOrigins: cfg.App.CORSOrigins, // ["http://localhost:5173"]
    AllowMethods: []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
    AllowHeaders: []string{"Origin", "Content-Type", "Authorization"},
    MaxAge:       86400,
}))
```

### CSRF (cookie-based auth için)

JWT Bearer kullanıyorsan CSRF riski düşüktür (tarayıcı otomatik header eklemez). Cookie session kullanırsan:

```go
import "github.com/gofiber/fiber/v3/middleware/csrf"

app.Use(csrf.New(csrf.Config{
    CookieName:     "csrf_token",
    CookieSameSite: "Strict",
    KeyLookup:      "header:X-CSRF-Token",
}))
```

TaskFlow JWT modunda: CSRF **opsiyonel**; dokümante et.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Login'e 6 kez hızlı istek → 6.'da 429.
2. Workspace list 2. istek → cache hit (Redis MONITOR ile).
3. Workspace oluştur → cache invalidate, list güncel.
4. CORS: farklı origin'den preflight OPTIONS → doğru header.
5. `CORS_ORIGINS` boş → istek reddedilsin.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Rate limit sadece production'da | Dev'de de test et (gevşek limit) |
| Cache invalidate unutmak | Her write'ta ilgili key sil |
| `AllowOrigins: *` + credentials | Güvenlik riski; spesifik origin |
| Redis yokken panic | Graceful degrade: cache miss → DB |
| CSRF'yi JWT'de zorunlu sanmak | Bearer token'da genelde gerekmez |

---

## 6. Mini Quiz

**S1:** Login rate limit neden global'den sıkı?

**S2:** Cache-aside pattern nedir?

**S3:** JWT ile CSRF neden düşük risk?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Brute-force saldırı hedefi; credential deneme sınırlanmalı.

**C2:** Önce cache bak, yoksa DB'den al ve cache'e yaz.

**C3:** Tarayıcı cross-site otomatik Authorization header göndermez.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Rate limit + Redis cache + CORS middleware. Cache invalidation testi.

Commit: `feat: rate limit, redis cache, CORS (ders 8.15)`

---

## Sonraki Ders

→ [Ders 8.16 — Audit log — kim ne yaptı?](08-16-audit-log-kim-ne-yapti.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
