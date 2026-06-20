# Ders 8.20 — Docker Compose ile Çalıştırma

🏆 **Seviye:** Uzman  
**Süre:** ~60 dakika  
**Ön koşul:** Ders 8.19

---

## 1. Bu Nedir?

**Docker Compose**, tüm TaskFlow bağımlılıklarını tek komutla ayağa kaldırır:

```
API + PostgreSQL + Redis + MinIO + Mailpit
```

Tek komut: `docker compose up -d`
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

- "Bende çalışıyor" → herkes aynı ortam
- Onboarding: `git clone && docker compose up`
- Production'a yakın lokal test
- CI ile aynı imajlar

---

## 3. Nasıl Yapılır?

### `Dockerfile`

```dockerfile
# Build stage
FROM golang:1.26.4-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /taskflow ./cmd/api

# Run stage
FROM alpine:3.20
RUN apk add --no-cache ca-certificates tzdata
WORKDIR /app
COPY --from=builder /taskflow .
COPY migrations ./migrations
EXPOSE 3000
CMD ["./taskflow"]
```

### `docker-compose.yml`

```yaml
services:
  api:
    build: .
    ports:
      - "3000:3000"
    environment:
      APP_ENV: development
      PORT: 3000
      DATABASE_URL: postgres://taskflow:taskflow@postgres:5432/taskflow?sslmode=disable
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET: dev-secret-min-32-chars-long!!
      S3_ENDPOINT: minio:9000
      S3_ACCESS_KEY: minioadmin
      S3_SECRET_KEY: minioadmin
      S3_BUCKET: taskflow
      S3_USE_SSL: "false"
      SMTP_HOST: mailpit
      SMTP_PORT: 1025
      SMTP_FROM: noreply@taskflow.local
      CORS_ORIGINS: http://localhost:5173
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
      minio:
        condition: service_started

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: taskflow
      POSTGRES_PASSWORD: taskflow
      POSTGRES_DB: taskflow
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U taskflow"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    volumes:
      - miniodata:/data

  mailpit:
    image: axllent/mailpit:latest
    ports:
      - "1025:1025"
      - "8025:8025"

volumes:
  pgdata:
  miniodata:
```

### Migration başlangıçta

`main.go`'da zaten `RunMigrations` var. Alternatif init container:

```yaml
  migrate:
    image: migrate/migrate
    volumes:
      - ./migrations:/migrations
    command: ["-path", "/migrations", "-database", "postgres://taskflow:taskflow@postgres:5432/taskflow?sslmode=disable", "up"]
    depends_on:
      postgres:
        condition: service_healthy
```

### `.dockerignore`

```
.git
bin/
coverage.out
.env
notlarim/
```

### Komutlar

```powershell
docker compose up -d --build
docker compose logs -f api
curl http://localhost:3000/api/v1/health
docker compose down -v   # volume'larla birlikte sil
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. `docker compose up -d --build` → tüm servisler healthy.
2. Kayıt + login + task oluştur (curl).
3. Mailpit'te email kontrol.
4. MinIO console'da (9001) dosya eki gör.
5. `docker compose down -v` → temiz slate.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| `localhost` container içinde | Service adı kullan: `postgres`, `redis` |
| Migration API'den önce | `depends_on` + healthcheck |
| Volume silmeden schema drift | `down -v` veya migrate down |
| Dev Dockerfile production'a | Multi-stage; küçük alpine image |
| Secret'lar compose'da plain | `.env` file + compose `env_file` |

---

## 6. Mini Quiz

**S1:** Multi-stage Dockerfile avantajı?

**S2:** `depends_on: condition: service_healthy` neden?

**S3:** Container'da `DATABASE_URL` host neden `postgres`?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Final image küçük; build araçları dahil değil.

**C2:** API, PostgreSQL hazır olmadan bağlanmaya çalışmasın.

**C3:** Docker network'te service DNS adı hostname olur.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Dockerfile + docker-compose.yml + README "Quick Start" bölümü.

Commit: `deploy: Docker Compose full stack (ders 8.20)`

---

## Sonraki Ders

→ [Ders 8.21 — Performans benchmark ve optimizasyon](08-21-performans-benchmark-ve-optimizasyon.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
