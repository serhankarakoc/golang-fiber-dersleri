# Ders 7.5 — Ortam Ayrımı: Dev / Staging / Prod

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 7.1, 7.4

---

## 1. Bu Nedir?

**Ortam ayrımı**, uygulamanın farklı lifecycle aşamalarında farklı yapılandırma ve altyapı kullanmasıdır:

| Ortam | Amaç | Veri | Erişim |
|-------|------|------|--------|
| **dev** | Geliştirme | Fake/seed | Geliştirici |
| **staging** | Prod öncesi doğrulama | Anonim prod kopyası | Takım |
| **prod** | Gerçek kullanıcı | Gerçek | Herkes |

Kod **tek**; config **ortama göre** değişir (`APP_ENV=production`).
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

- Dev'de debug log → prod'da PII sızıntısı
- Staging'de load test → prod DB'yi çökertme
- Prod'da CORS `*` → güvenlik felaketi
- Migration önce staging'de test → prod'da downtime önleme

12-factor III (Config) ve X (Parity) bu dersin temelidir.

---

## 3. Nasıl Yapılır?

### Ortam bazlı config

```go
// internal/config/config.go
type Config struct {
    Env            string
    LogLevel       slog.Level
    CORSOrigins    []string
    RateLimitRPS   int
    DBMaxOpenConns int
    EnablePprof    bool
}

func Load() (*Config, error) {
    env := os.Getenv("APP_ENV")
    if env == "" {
        env = "development"
    }

    cfg := &Config{Env: env}

    switch env {
    case "production":
        cfg.LogLevel = slog.LevelInfo
        cfg.CORSOrigins = strings.Split(os.Getenv("CORS_ORIGINS"), ",")
        cfg.RateLimitRPS = 100
        cfg.DBMaxOpenConns = 50
        cfg.EnablePprof = false
    case "staging":
        cfg.LogLevel = slog.LevelDebug
        cfg.CORSOrigins = []string{"https://staging.example.com"}
        cfg.RateLimitRPS = 200
        cfg.DBMaxOpenConns = 20
        cfg.EnablePprof = true
    default: // development
        cfg.LogLevel = slog.LevelDebug
        cfg.CORSOrigins = []string{"http://localhost:3000", "http://localhost:5173"}
        cfg.RateLimitRPS = 0 // limitsiz
        cfg.DBMaxOpenConns = 5
        cfg.EnablePprof = true
    }
    return cfg, nil
}
```

### Env dosyaları (sadece dev)

```bash
# .env.development (gitignore)
APP_ENV=development
DATABASE_URL=postgres://app:secret@localhost:5432/appdb?sslmode=disable
JWT_SECRET=dev-only-not-for-prod
LOG_LEVEL=debug
```

```bash
# .env.example (commit edilir — değer yok)
APP_ENV=
DATABASE_URL=
JWT_SECRET=
REDIS_URL=
CORS_ORIGINS=
```

### Fiber ortam davranışı

```go
func setupApp(cfg *config.Config) *fiber.App {
    app := fiber.New(fiber.Config{
        AppName:      "myapp-" + cfg.Env,
        ErrorHandler: customErrorHandler(cfg),
    })

    if cfg.Env != "production" {
        app.Use("/debug", pprof.New())
    }

    if cfg.Env == "production" {
        app.Use(recover.New(recover.Config{EnableStackTrace: false}))
    }

    return app
}
```

### Deployment matrisi

```yaml
# staging — docker-compose.staging.yml
services:
  api:
    image: ghcr.io/org/myapp:${VERSION}
    environment:
      APP_ENV: staging
    deploy:
      replicas: 2
```

```yaml
# prod — Kubernetes (Ders 7.8)
env:
  - name: APP_ENV
    value: "production"
```

### Parity kontrol listesi

| Bileşen | Dev | Staging | Prod |
|---------|-----|---------|------|
| PostgreSQL major version | 16 | 16 | 16 |
| Go version | 1.26.4 | 1.26.4 | 1.26.4 |
| TLS | Opsiyonel | Zorunlu | Zorunlu |
| Redis | Compose | Managed | Managed |
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. `APP_ENV` değiştirerek log seviyesi ve CORS farkını gözlemle.
2. `.env.example` oluştur; `.env` gitignore'da olsun.
3. Staging deploy checklist yaz (5 madde).
4. Notları `notlarim/7.5.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Prod DB URL dev'de | Ayrı DATABASE_URL per env |
| `if debug` hardcoded | `cfg.Env` kontrolü |
| Staging = prod scale yok | Staging'de de HA test et |
| Feature flag yok | LaunchDarkly veya env flag |
| Staging'e prod veri kopyası PII | Anonimleştirme zorunlu |

---

## 6. Mini Quiz

**S1:** Ortamlar arası ne değişir, ne değişmez?  
**S2:** Staging'in amacı nedir?  
**S3:** `.env.example` neden commit edilir?  
**S4:** Dev/prod parity neden önemli?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Config/değişir; kod/deploy artefact aynı kalır.  
**C2:** Production deploy öncesi son doğrulama; gerçekçi test.  
**C3:** Gerekli env key'lerin şablonu; secret içermez.  
**C4:** "Staging'de çalıştı prod'da patladı" sınıfını azaltır.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** 3 ortam config struct + validation. Production'da `JWT_SECRET` < 32 karakter ise panic. README'de ortam tablosu.

---

## Sonraki Ders

→ [Ders 7.6 — Secret yönetimi — env, Vault, Docker secrets](07-06-secret-yonetimi-env-vault-docker-secrets.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
