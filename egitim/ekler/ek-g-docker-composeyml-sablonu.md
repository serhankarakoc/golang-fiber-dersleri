# Ek G — docker-compose.yml Şablonu (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.20

---

## 1. Bu Nedir?

TaskFlow tam stack **docker-compose.yml** şablonu: API + PostgreSQL + Redis + MinIO + Mailpit.

---

## 2. Neden Lazım?

- Tek komutla tüm bağımlılıklar
- Ekip ortam standardizasyonu
- CI/staging ile aynı imajlar

---

## 3. Tam Şablon

```yaml
# docker-compose.yml — TaskFlow Full Stack
# Kullanım: docker compose up -d --build

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: taskflow-api
    restart: unless-stopped
    ports:
      - "${PORT:-3000}:3000"
    environment:
      APP_ENV: ${APP_ENV:-development}
      PORT: "3000"
      DATABASE_URL: postgres://taskflow:taskflow@postgres:5432/taskflow?sslmode=disable
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET: ${JWT_SECRET:-dev-secret-min-32-chars-long!!}
      JWT_ACCESS_TTL: ${JWT_ACCESS_TTL:-15m}
      JWT_REFRESH_TTL: ${JWT_REFRESH_TTL:-168h}
      S3_ENDPOINT: minio:9000
      S3_ACCESS_KEY: minioadmin
      S3_SECRET_KEY: minioadmin
      S3_BUCKET: taskflow
      S3_USE_SSL: "false"
      SMTP_HOST: mailpit
      SMTP_PORT: "1025"
      SMTP_FROM: noreply@taskflow.local
      CORS_ORIGINS: ${CORS_ORIGINS:-http://localhost:5173}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
      minio:
        condition: service_started
      mailpit:
        condition: service_started
    networks:
      - taskflow-net

  postgres:
    image: postgres:16-alpine
    container_name: taskflow-postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: taskflow
      POSTGRES_PASSWORD: taskflow
      POSTGRES_DB: taskflow
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U taskflow -d taskflow"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - taskflow-net

  redis:
    image: redis:7-alpine
    container_name: taskflow-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redisdata:/data
    networks:
      - taskflow-net

  minio:
    image: minio/minio:latest
    container_name: taskflow-minio
    command: server /data --console-address ":9001"
    restart: unless-stopped
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - miniodata:/data
    networks:
      - taskflow-net

  mailpit:
    image: axllent/mailpit:latest
    container_name: taskflow-mailpit
    restart: unless-stopped
    ports:
      - "1025:1025"
      - "8025:8025"
    networks:
      - taskflow-net

  # Opsiyonel: migrate init
  migrate:
    image: migrate/migrate:v4.17.0
    container_name: taskflow-migrate
    volumes:
      - ./migrations:/migrations:ro
    command:
      - "-path=/migrations"
      - "-database=postgres://taskflow:taskflow@postgres:5432/taskflow?sslmode=disable"
      - "up"
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - taskflow-net
    profiles:
      - migrate

volumes:
  pgdata:
  redisdata:
  miniodata:

networks:
  taskflow-net:
    driver: bridge
```

### Dockerfile (referans)

```dockerfile
FROM golang:1.26.4-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /taskflow ./cmd/api

FROM alpine:3.20
RUN apk add --no-cache ca-certificates tzdata
WORKDIR /app
COPY --from=builder /taskflow .
COPY migrations ./migrations
EXPOSE 3000
CMD ["./taskflow"]
```

### Komutlar

```powershell
docker compose up -d --build
docker compose --profile migrate up migrate   # sadece migration
docker compose logs -f api
docker compose down -v
```

---

## 4. Dene

Tüm servisler ayakta mı: `docker compose ps`

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| `localhost` container içinde | Service adı: `postgres`, `redis` |
| Volume birikimi | `down -v` ile temizle |
| JWT secret zayıf prod'da | `.env` ile override |

---

## 7. Ödev

Şablonu kopyala; `docker compose up` ile health check doğrula.

---

## Sonraki Ek

→ [Ek H — Makefile şablonu](ek-h-makefile-sablonu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
