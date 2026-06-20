# Ders 7.1 — 12-Factor App Prensipleri

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Ön koşul:** Bölüm 6 tamamlanmış

---

## 1. Bu Nedir?

**12-Factor App**, SaaS uygulamalarını bulutta ölçeklenebilir şekilde geliştirmek için 12 prensip tanımlar (Heroku, 2011). Go Fiber API'nizi production'a taşırken bu prensipler yol haritanızdır.

| # | Prensip | Go/Fiber karşılığı |
|---|---------|-------------------|
| I | Codebase | Tek repo, çok deploy |
| II | Dependencies | `go.mod` — explicit, vendored opsiyonel |
| III | Config | Env variable (`os.Getenv`) |
| IV | Backing services | PostgreSQL, Redis attachable resource |
| V | Build, release, run | Docker multi-stage (Ders 7.2) |
| VI | Processes | Stateless process; state DB/Redis'te |
| VII | Port binding | Fiber `Listen(":8080")` |
| VIII | Concurrency | Goroutine, worker, prefork |
| IX | Disposability | Graceful shutdown (Bölüm 5) |
| X | Dev/prod parity | Docker Compose (Ders 7.4) |
| XI | Logs | stdout → Loki/ELK (Ders 7.10) |
| XII | Admin processes | Migration one-off job |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

12-factor olmayan uygulama:

- Config hardcoded → staging'de prod DB'ye bağlanır
- Local disk'e dosya yazar → Kubernetes pod restart'ta kaybolur
- Log dosyası → container'da kaybolur
- Graceful shutdown yok → deploy sırasında istek kesilir

Bu prensipler **cloud-native** mimarinin temelidir.

---

## 3. Nasıl Yapılır?

### III. Config — env tabanlı yapılandırma

```go
// internal/config/config.go
package config

import (
    "fmt"
    "os"
    "strconv"
    "time"
)

type Config struct {
    Env         string
    Port        string
    DatabaseURL string
    RedisURL    string
    JWTSecret   string
    ReadTimeout time.Duration
}

func Load() (*Config, error) {
    cfg := &Config{
        Env:         getEnv("APP_ENV", "development"),
        Port:        getEnv("PORT", "8080"),
        DatabaseURL: os.Getenv("DATABASE_URL"),
        RedisURL:    os.Getenv("REDIS_URL"),
        JWTSecret:   os.Getenv("JWT_SECRET"),
        ReadTimeout: getDurationEnv("READ_TIMEOUT", 10*time.Second),
    }

    if cfg.DatabaseURL == "" {
        return nil, fmt.Errorf("DATABASE_URL zorunlu")
    }
    if cfg.Env == "production" && cfg.JWTSecret == "" {
        return nil, fmt.Errorf("production'da JWT_SECRET zorunlu")
    }
    return cfg, nil
}

func getEnv(key, fallback string) string {
    if v := os.Getenv(key); v != "" {
        return v
    }
    return fallback
}

func getDurationEnv(key string, fallback time.Duration) time.Duration {
    if v := os.Getenv(key); v != "" {
        if d, err := time.ParseDuration(v); err == nil {
            return d
        }
    }
    return fallback
}
```

### VI. Stateless process

```go
// YANLIŞ — pod içi state
var sessionStore = make(map[string]Session)

// DOĞRU — Redis
func GetSession(ctx context.Context, id string) (*Session, error) {
    return redisClient.Get(ctx, "session:"+id).Result()
}
```

### IX. Disposability — graceful shutdown

```go
func main() {
    app := fiber.New()
    // routes...

    go func() {
        if err := app.Listen(":" + cfg.Port); err != nil {
            log.Fatal(err)
        }
    }()

    quit := make(chan os.Signal, 1)
    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
    <-quit

    ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()
    if err := app.ShutdownWithContext(ctx); err != nil {
        log.Fatal(err)
    }
}
```

### XI. Logs — stdout

```go
// slog JSON → stdout → Promtail → Loki
logger := slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
    Level: slog.LevelInfo,
}))
slog.SetDefault(logger)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Hardcoded config içeren bir dosya bulun; env'e taşıyın.
2. Local disk'e yazan kod varsa object storage veya DB'ye yönlendirin.
3. 12 prensipten projenize uymayan 3 madde listeleyin; düzeltme planı yazın.
4. Notları `notlarim/7.1.md` dosyasına kaydedin.

---

## 5. Sık Yapılan Hatalar

| Hata | Prensip ihlali | Çözüm |
|------|----------------|-------|
| `.env` commit | III Config | `.gitignore`; Secrets manager |
| Upload `/tmp`'e | VI Stateless | S3/MinIO |
| Log dosyası | XI Logs | stdout |
| `SIGKILL` ignore | IX Disposability | Shutdown handler |
| Dev SQLite, prod PG farklı SQL | X Parity | Her ortamda PG (Compose) |

---

## 6. Mini Quiz

**S1:** Config neden env variable'da tutulmalı?  
**S2:** Stateless process ne demek?  
**S3:** Port binding prensibi Fiber'da nasıl karşılanır?  
**S4:** Admin process örneği nedir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Ortamlar arası fark kod değiştirmeden yönetilir; secret repoda olmaz.  
**C2:** Process bellek/disk'te kalıcı kullanıcı state tutmaz; horizontal scale mümkün.  
**C3:** Uygulama kendi HTTP portunu dinler; webserver olarak deploy edilir.  
**C4:** DB migration, seed, batch job — release ile aynı build, ayrı one-off çalıştırma.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Projenizi 12-factor checklist ile denetle. Excel/Markdown tablo: her prensip ✅/❌ + aksiyon. En az 3 ❌ maddesini bu hafta düzelt.

---

## Sonraki Ders

→ [Ders 7.2 — Dockerfile — multi-stage build, distroless](07-02-dockerfile-multi-stage-build-distroless.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
