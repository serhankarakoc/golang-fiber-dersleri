# Ek F — .env Örnek Dosyası (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.5

---

## 1. Bu Nedir?

TaskFlow için **`.env.example`** şablonu. Gerçek `.env` git'e commit edilmez; bu dosya kopyalanır.

---

## 2. Neden Lazım?

- Hangi ortam değişkeni gerekli tek bakışta
- Onboarding: `cp .env.example .env`
- Production secret yönetimi referansı

---

## 3. Tam Şablon

Dosya adı: **`.env.example`** (kopyala → `.env`)

```env
# =============================================================================
# TaskFlow API — Ortam Değişkenleri
# Kopyala: cp .env.example .env
# UYARI: .env dosyasını asla git'e commit etme!
# =============================================================================

# --- Uygulama ---
APP_ENV=development
PORT=3000
# Virgülle ayrılmış origin listesi
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# --- PostgreSQL ---
DATABASE_URL=postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable
DB_MAX_CONNS=25
DB_MIN_CONNS=5
DB_MAX_CONN_LIFETIME=30m

# --- JWT ---
# Production'da min 32 karakter, rastgele üretilmiş secret kullan!
JWT_SECRET=dev-secret-min-32-chars-long!!
JWT_ACCESS_TTL=15m
JWT_REFRESH_TTL=168h

# --- Redis ---
REDIS_URL=redis://localhost:6379/0

# --- MinIO / S3 ---
S3_ENDPOINT=localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_BUCKET=taskflow
S3_USE_SSL=false

# --- SMTP (Mailpit lokal) ---
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_FROM=noreply@taskflow.local

# --- Feature Flags (opsiyonel) ---
FF_SSE=true
FF_NEW_BOARD=false

# --- Observability (opsiyonel) ---
LOG_LEVEL=debug
# SENTRY_DSN=

# --- Go Runtime (opsiyonel, container) ---
# GOGC=100
# GOMEMLIMIT=450MiB
```

### Production örnek (referans — değerleri secret manager'dan al)

```env
APP_ENV=production
PORT=3000
CORS_ORIGINS=https://app.taskflow.com
DATABASE_URL=postgres://user:PASS@db.host:5432/taskflow?sslmode=require
JWT_SECRET=<secrets-manager-64-char-random>
REDIS_URL=rediss://redis.host:6379/0
S3_ENDPOINT=s3.amazonaws.com
S3_USE_SSL=true
```

### `.gitignore` satırı

```
.env
.env.local
.env.*.local
```

---

## 4. Dene

```powershell
Copy-Item .env.example .env
go run ./cmd/api
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| `.env` commit | Sadece `.env.example` |
| Production'da dev secret | Validate() ile yakala |
| `sslmode=disable` prod'da | `require` veya `verify-full` |

---

## 7. Ödev

`.env.example`'ı projene ekle; eksik değişken varsa 8.5 config'e ekle.

---

## Sonraki Ek

→ [Ek G — docker-compose.yml](ek-g-docker-composeyml-sablonu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
