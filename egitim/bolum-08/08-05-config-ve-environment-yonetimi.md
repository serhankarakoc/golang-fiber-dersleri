# Ders 8.5 — Config ve Environment Yönetimi

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 8.4

---

## 1. Bu Nedir?

**Config yönetimi**, uygulamanın ortama göre (development, staging, production) farklı ayarlarla çalışmasını sağlar. Kaynak sırası:

```
1. Ortam değişkeni (en yüksek öncelik)
2. .env dosyası (lokal geliştirme)
3. Varsayılan değer (sadece dev için güvenli)
```

TaskFlow config yapısı:

```go
type Config struct {
    App      AppConfig
    Database DatabaseConfig
    JWT      JWTConfig
    Redis    RedisConfig
    Storage  StorageConfig
    Email    EmailConfig
}
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- **Güvenlik:** `JWT_SECRET` kodda hardcode edilmemeli
- **Esneklik:** Staging'de farklı DB, prod'da farklı rate limit
- **12-Factor App:** Config ortamda; deploy artefaktında değil
- **Hata önleme:** Prod'da `dev-secret` kullanımını başlangıçta yakala

---

## 3. Nasıl Yapılır?

### `internal/config/config.go` — genişletilmiş

```go
package config

import (
    "fmt"
    "os"
    "strconv"
    "time"

    "github.com/joho/godotenv"
)

type Config struct {
    App      AppConfig
    Database DatabaseConfig
    JWT      JWTConfig
    Redis    RedisConfig
    Storage  StorageConfig
}

type AppConfig struct {
    Env         string
    Port        string
    CORSOrigins []string
}

type DatabaseConfig struct {
    URL             string
    MaxConns        int32
    MinConns        int32
    MaxConnLifetime time.Duration
}

type JWTConfig struct {
    Secret           string
    AccessTTL        time.Duration
    RefreshTTL       time.Duration
}

type RedisConfig struct {
    URL string
}

type StorageConfig struct {
    Endpoint  string
    AccessKey string
    SecretKey string
    Bucket    string
    UseSSL    bool
}

func Load() (*Config, error) {
    _ = godotenv.Load()

    cfg := &Config{
        App: AppConfig{
            Env:         getEnv("APP_ENV", "development"),
            Port:        getEnv("PORT", "3000"),
            CORSOrigins: splitEnv("CORS_ORIGINS", "http://localhost:5173"),
        },
        Database: DatabaseConfig{
            URL:             mustEnv("DATABASE_URL"),
            MaxConns:        int32(getEnvInt("DB_MAX_CONNS", 25)),
            MinConns:        int32(getEnvInt("DB_MIN_CONNS", 5)),
            MaxConnLifetime: getEnvDuration("DB_MAX_CONN_LIFETIME", 30*time.Minute),
        },
        JWT: JWTConfig{
            Secret:     mustEnv("JWT_SECRET"),
            AccessTTL:  getEnvDuration("JWT_ACCESS_TTL", 15*time.Minute),
            RefreshTTL: getEnvDuration("JWT_REFRESH_TTL", 7*24*time.Hour),
        },
        Redis: RedisConfig{
            URL: getEnv("REDIS_URL", "redis://localhost:6379/0"),
        },
        Storage: StorageConfig{
            Endpoint:  getEnv("S3_ENDPOINT", "localhost:9000"),
            AccessKey: getEnv("S3_ACCESS_KEY", "minioadmin"),
            SecretKey: getEnv("S3_SECRET_KEY", "minioadmin"),
            Bucket:    getEnv("S3_BUCKET", "taskflow"),
            UseSSL:    getEnvBool("S3_USE_SSL", false),
        },
    }

    if err := cfg.Validate(); err != nil {
        return nil, err
    }
    return cfg, nil
}

func (c *Config) Validate() error {
    if c.App.Env == "production" {
        if len(c.JWT.Secret) < 32 {
            return fmt.Errorf("JWT_SECRET production'da en az 32 karakter olmalı")
        }
        if c.JWT.Secret == "dev-secret-change-in-prod" {
            return fmt.Errorf("production'da varsayılan JWT_SECRET kullanılamaz")
        }
    }
    if c.Database.URL == "" {
        return fmt.Errorf("DATABASE_URL zorunlu")
    }
    return nil
}

// yardımcı fonksiyonlar: getEnv, mustEnv, getEnvInt, getEnvBool, getEnvDuration, splitEnv
```

### `.env.example` — tam liste

```env
# Uygulama
APP_ENV=development
PORT=3000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Veritabanı
DATABASE_URL=postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable
DB_MAX_CONNS=25
DB_MIN_CONNS=5
DB_MAX_CONN_LIFETIME=30m

# JWT
JWT_SECRET=dev-secret-min-32-chars-long!!
JWT_ACCESS_TTL=15m
JWT_REFRESH_TTL=168h

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO / S3
S3_ENDPOINT=localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_BUCKET=taskflow
S3_USE_SSL=false
```

### Ortam ayrımı tablosu

| Ayar | development | production |
|------|-------------|------------|
| `APP_ENV` | development | production |
| `JWT_ACCESS_TTL` | 1h (rahat test) | 15m |
| Log seviyesi | debug | info |
| `sslmode` | disable | require |
| Rate limit | gevşek | sıkı |

### Config testi

```go
// internal/config/config_test.go
func TestValidate_RejectsWeakSecretInProd(t *testing.T) {
    cfg := &Config{
        App: AppConfig{Env: "production"},
        JWT: JWTConfig{Secret: "short"},
        Database: DatabaseConfig{URL: "postgres://x"},
    }
    if err := cfg.Validate(); err == nil {
        t.Fatal("zayıf secret kabul edilmemeli")
    }
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `.env.example`'ı kopyala → `.env`; uygulamayı başlat.
2. `JWT_SECRET`'i sil; uygulamanın hata verdiğini gör (`mustEnv`).
3. `APP_ENV=production` + kısa secret → validate hatası.
4. `PORT=0` ile geçersiz port davranışını gözlemle.
5. Config struct'ını JSON'a çevirip loglama — **secret'ları maskele**:

```go
log.Printf("config loaded env=%s port=%s", cfg.App.Env, cfg.App.Port)
// JWT_SECRET ASLA loglanmaz
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Secret'ı loglamak | Sadece var/yok kontrolü logla |
| `.env` production'da | K8s/Docker secret veya env inject |
| Her yerde `os.Getenv` | Tek `config.Load()` noktası |
| Varsayılan secret production'da | `Validate()` ile yakala |
| Duration parse hatası | `15m`, `168h` formatını dokümante et |

---

## 6. Mini Quiz

**S1:** Ortam değişkeni ile `.env` çakışırsa hangisi kazanır?

**S2:** `mustEnv` ile `getEnv` farkı?

**S3:** Production'da neden `JWT_SECRET` min 32 karakter?

**S4:** 12-Factor App'te config nerede tutulur?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Ortam değişkeni (process env) önceliklidir.

**C2:** `mustEnv` boşsa panic/error; `getEnv` fallback döner.

**C3:** Brute-force ve token tahmin saldırılarına karşı entropy.

**C4:** Ortamda (environment); kod veya build artefaktında değil.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

1. Genişletilmiş `Config` struct + `Validate()`
2. Tam `.env.example`
3. En az 2 config unit testi
4. README'de ortam değişkenleri tablosu

Commit: `feat: structured config with validation (ders 8.5)`

---

## Sonraki Ders

→ [Ders 8.6 — Kullanıcı kayıt/giriş (JWT + refresh token)](08-06-kullanici-kayit-giris-jwt-refresh-token.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
