# Ders 8.3 — Proje İskeleti Oluşturma

🏆 **Seviye:** Uzman  
**Süre:** ~60 dakika  
**Ön koşul:** Ders 8.2

---

## 1. Bu Nedir?

**Proje iskeleti**, Go modülü, klasör yapısı, bağımlılıklar ve çalışan minimal HTTP sunucusudur. TaskFlow'da **Clean Architecture** ilhamlı ama pragmatik bir yapı kullanıyoruz.

```
taskflow/
├── cmd/
│   └── api/
│       └── main.go          # Giriş noktası
├── internal/
│   ├── config/              # Ortam değişkenleri
│   ├── handler/             # HTTP handler'lar
│   ├── middleware/          # Auth, RBAC, rate limit
│   ├── service/             # İş kuralları
│   ├── repository/          # DB erişimi
│   └── domain/              # Entity + hata tipleri
├── migrations/              # SQL migration dosyaları
├── docs/                    # requirements, ER, OpenAPI
├── docker/
├── Makefile
├── go.mod
└── .env.example
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tutarlı klasör yapısı olmadan:

- `main.go` 2000 satıra şişer
- Test yazmak imkansızlaşır (handler + DB iç içe)
- Yeni özellik eklerken "bu kod nereye gider?" sorusu kaybolur

Go topluluğunda `internal/` paketi dışarıdan import edilemez — bu bilinçli bir sınır.

---

## 3. Nasıl Yapılır?

### Adım 1 — Modül oluştur

```powershell
cd taskflow
go mod init github.com/kullanici/taskflow
```

### Adım 2 — Bağımlılıkları ekle

```powershell
go get github.com/gofiber/fiber/v3@latest
go get github.com/jackc/pgx/v5
go get github.com/golang-migrate/migrate/v4
go get github.com/golang-jwt/jwt/v5
go get github.com/joho/godotenv
go get golang.org/x/crypto
```

### Adım 3 — `cmd/api/main.go`

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
    "github.com/kullanici/taskflow/internal/config"
    "github.com/kullanici/taskflow/internal/handler"
)

func main() {
    cfg, err := config.Load()
    if err != nil {
        log.Fatal("config:", err)
    }

    app := fiber.New(fiber.Config{
        AppName:      "TaskFlow API",
        ServerHeader: "TaskFlow",
        ErrorHandler: handler.GlobalErrorHandler,
    })

    api := app.Group("/api/v1")
    api.Get("/health", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "status":  "ok",
            "version": "0.1.0",
        })
    })

    addr := ":" + cfg.Port
    log.Printf("TaskFlow listening on %s", addr)
    if err := app.Listen(addr); err != nil {
        log.Fatal(err)
    }
}
```

### Adım 4 — `internal/config/config.go`

```go
package config

import (
    "os"

    "github.com/joho/godotenv"
)

type Config struct {
    Port        string
    DatabaseURL string
    JWTSecret   string
    Env         string
}

func Load() (*Config, error) {
    _ = godotenv.Load() // .env yoksa sorun değil

    return &Config{
        Port:        getEnv("PORT", "3000"),
        DatabaseURL: getEnv("DATABASE_URL", "postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable"),
        JWTSecret:   getEnv("JWT_SECRET", "dev-secret-change-in-prod"),
        Env:         getEnv("APP_ENV", "development"),
    }, nil
}

func getEnv(key, fallback string) string {
    if v := os.Getenv(key); v != "" {
        return v
    }
    return fallback
}
```

### Adım 5 — `internal/handler/error.go`

```go
package handler

import (
    "github.com/gofiber/fiber/v3"
)

type APIError struct {
    Code    string `json:"code"`
    Message string `json:"message"`
}

func GlobalErrorHandler(c fiber.Ctx, err error) error {
    code := fiber.StatusInternalServerError
    apiErr := APIError{Code: "INTERNAL_ERROR", Message: "Beklenmeyen hata"}

    if e, ok := err.(*fiber.Error); ok {
        code = e.Code
        apiErr.Message = e.Message
    }

    return c.Status(code).JSON(fiber.Map{"error": apiErr})
}
```

### Adım 6 — `.env.example`

```env
PORT=3000
APP_ENV=development
DATABASE_URL=postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable
JWT_SECRET=dev-secret-min-32-chars-long!!
```

### Adım 7 — Çalıştır

```powershell
go run ./cmd/api
curl http://localhost:3000/api/v1/health
```

Beklenen yanıt:

```json
{"status":"ok","version":"0.1.0"}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Yukarıdaki yapıyı oluştur; `go mod tidy` çalıştır.
2. `GET /api/v1/health` 200 döndüğünü doğrula.
3. `PORT=4000` ile farklı portta başlat.
4. Bilerek hatalı route'a istek at: `GET /api/v1/unknown` → 404 gözlemle.
5. `notlarim/8.3.md`: "Neden `cmd/` ve `internal/` ayrı?" sorusunu 3 cümleyle cevapla.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her şeyi `main.go`'ya yazmak | Handler/service/repository ayır |
| `internal` yerine `pkg` kullanmak | Sadece dışa açılacak kod `pkg/`'de |
| `.env`'i git'e commit etmek | Sadece `.env.example` commit et |
| Fiber v2 import (`fiber/v2`) | `github.com/gofiber/fiber/v3` kullan |
| `go run main.go` (kök dizinde) | `go run ./cmd/api` — standart layout |

---

## 6. Mini Quiz

**S1:** `internal/` paketinin Go'daki özel anlamı nedir?

**S2:** Config neden `main`'de değil ayrı pakette?

**S3:** Global error handler ne işe yarar?

**S4:** Health endpoint neden `/api/v1` altında?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Parent modül dışından import edilemez; API yüzeyini sınırlar.

**C2:** Test edilebilirlik ve tek sorumluluk; ortam değişkenleri tek yerden yönetilir.

**C3:** Tüm hataları tutarlı JSON formatında döndürür.

**C4:** API versiyonlama; v2 geldiğinde `/api/v2` eklenebilir.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

TaskFlow iskeletini oluştur:

- Klasör yapısı (yukarıdaki gibi)
- Çalışan health endpoint
- `.env.example` + `.gitignore` (`.env`, `bin/` dahil)
- `Makefile` ile `make run` hedefi (Ek H'ye bak)

Commit: `feat: scaffold TaskFlow project structure (ders 8.3)`

---

## Sonraki Ders

→ [Ders 8.4 — PostgreSQL migration'ları](08-04-postgresql-migrationlari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
