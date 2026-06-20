# Ders 4.1.6 — Konfigürasyon: env, .env, config struct, validation

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.1.5

---

## 1. Bu Nedir?

Konfigürasyon, uygulamanın **ortam değişkenlerinden** okunan ayarlarıdır: port, DB URL, JWT secret.

**Benzetme:** Arabanın gösterge paneli — motor (kod) aynı, ayarlar (env) ortama göre değişir.

TaskFlow `Config` struct'ı tüm ayarları tek yerde toplar ve başlangıçta doğrular.
Günlük hayat analojisi:

> Havaalanı **güvenlik kontrolü** gibidir: her yolcu (istek) X-ray'den (logger) geçer, bilet kontrol edilir (auth), tehlikeli eşya alınır (CORS/CSRF). Kontrol sırası yanlışsa ya herkes içeri girer ya da kimse geçemez.


---

## 2. Neden Lazım?

Secret'ları koda gömersen git geçmişinde kalır. Her ortamda (dev/staging/prod) farklı değer gerekir. Config struct ile eksik değişkeni uygulama başlamadan yakalarsın.

---

## 3. Nasıl Yapılır?

```go
// internal/config/config.go
package config

import (
    "errors"
    "os"

    "github.com/joho/godotenv"
)

type Config struct {
    Port        string
    DatabaseURL string
    RedisURL    string
    JWTSecret   string
}

func Load() (*Config, error) {
    _ = godotenv.Load() // .env varsa oku
    cfg := &Config{
        Port:        getenv("APP_PORT", "3000"),
        DatabaseURL: os.Getenv("DATABASE_URL"),
        RedisURL:    os.Getenv("REDIS_URL"),
        JWTSecret:   os.Getenv("JWT_SECRET"),
    }
    if cfg.DatabaseURL == "" {
        return nil, errors.New("DATABASE_URL zorunlu")
    }
    if len(cfg.JWTSecret) < 32 {
        return nil, errors.New("JWT_SECRET en az 32 karakter")
    }
    return cfg, nil
}

func getenv(k, def string) string {
    if v := os.Getenv(k); v != "" {
        return v
    }
    return def
}
```

`.env.example`:
```env
APP_PORT=3000
DATABASE_URL=postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=degistir-bunu-en-az-32-karakter-olmalı
```
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. `internal/config` paketini yaz.
2. `.env.example` oluştur; gerçek `.env` gitignore'da kalsın.
3. `JWT_SECRET` kısa vererek validation hatasını gör.
4. `go run ./cmd/api` ile doğru config'te başladığını doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Middleware'de `c.Body()` tüketip handler'a bırakmamak | Body bir kez okunur; kopyala veya Bind kullan |
| Auth'u Logger'dan önce koymak | Önce RequestID+Logger; auth korunan route grubunda |
| Secret'ı koda hardcode | Ortam değişkeni veya secret manager kullan |
| .env'i git'e commit | Sadece .env.example commit et |
| Config doğrulamasını atlamak | Başlangıçta zorunlu alanları kontrol et |
| Her yerde os.Getenv çağırmak | Tek Config struct'tan oku |

---

## 6. Mini Quiz

**S1:** Config struct neden tek yerde?

**S2:** godotenv ne yapar?

**S3:** JWT_SECRET neden 32+ karakter?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tüm ayarları merkezi yönetmek ve doğrulamak için
**C2:** Geliştirmede .env dosyasını ortam değişkenine yükler
**C3:** Brute-force ve zayıf anahtar riskini azaltır

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

Config'e `LogLevel` ve `Environment` (dev/prod) ekle. Prod'da debug log kapalı olsun.

---

## Sonraki Ders

→ [Ders 4.1.7 — Dependency injection](01-07-dependency-injection-manuel-wiring.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
