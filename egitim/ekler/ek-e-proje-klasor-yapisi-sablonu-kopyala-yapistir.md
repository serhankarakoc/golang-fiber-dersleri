# Ek E — Proje Klasör Yapısı Şablonu (Kopyala-Yapıştır)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.3

---

## 1. Bu Nedir?

TaskFlow ve benzeri Go + Fiber projeleri için **standart klasör yapısı**.

---

## 2. Neden Lazım?

- Tutarlı onboarding
- Clean architecture ilhamlı organizasyon
- Test, migration, deploy dosyaları doğru yerde

---

## 3. Tam Yapı

```
taskflow/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Ek J
├── cmd/
│   └── api/
│       └── main.go                # Giriş noktası
├── internal/
│   ├── config/
│   │   └── config.go
│   ├── domain/
│   │   ├── user.go
│   │   ├── task.go
│   │   ├── role.go
│   │   └── errors.go
│   ├── handler/
│   │   ├── auth_handler.go
│   │   ├── task_handler.go
│   │   └── error.go
│   ├── middleware/
│   │   ├── auth.go
│   │   └── rbac.go
│   ├── service/
│   │   ├── auth_service.go
│   │   └── task_service.go
│   ├── repository/
│   │   ├── user_repo.go
│   │   └── task_repo.go
│   ├── database/
│   │   ├── pool.go
│   │   └── migrate.go
│   ├── cache/
│   │   └── redis.go
│   ├── storage/
│   │   └── s3.go
│   ├── events/
│   │   └── bus.go
│   ├── jobs/
│   │   └── email_job.go
│   └── audit/
│       └── logger.go
├── migrations/
│   ├── 000001_init_schema.up.sql
│   └── 000001_init_schema.down.sql
├── test/
│   └── integration/
│       └── auth_test.go
├── docs/
│   ├── requirements.md
│   ├── er-schema.sql
│   ├── openapi.yaml
│   └── architecture.md
├── k8s/                           # Bonus 8.22
│   ├── deployment.yaml
│   └── service.yaml
├── scripts/
│   └── seed.sql
├── docker/
│   └── Dockerfile                 # veya kök Dockerfile
├── .env.example                   # Ek F
├── .gitignore
├── .golangci.yml                  # Ek I
├── docker-compose.yml             # Ek G
├── Makefile                       # Ek H
├── go.mod
├── go.sum
└── README.md
```

### Oluşturma scripti (PowerShell)

```powershell
$dirs = @(
    "cmd/api",
    "internal/config", "internal/domain", "internal/handler",
    "internal/middleware", "internal/service", "internal/repository",
    "internal/database", "internal/cache", "internal/storage",
    "internal/events", "internal/jobs", "internal/audit",
    "migrations", "test/integration", "docs", "k8s", "scripts",
    ".github/workflows"
)
foreach ($d in $dirs) { New-Item -ItemType Directory -Force -Path $d }
go mod init github.com/kullanici/taskflow
```

### Paket kuralları

| Paket | Dışarıdan import | İçerik |
|-------|------------------|--------|
| `cmd/` | ✓ (main) | Sadece wiring |
| `internal/` | ✗ | Tüm iş mantığı |
| `pkg/` | ✓ (opsiyonel) | Paylaşılan kütüphane |
| `test/` | — | Integration test |

---

## 4. Dene

Yukarıdaki yapıyı `mkdir` veya script ile oluştur; `go build ./...` boş main ile çalışsın.

---

## 7. Ödev

TaskFlow reposunun klasör yapısını bu şablona göre düzenle.

---

## Sonraki Ek

→ [Ek F — .env örnek dosyası](ek-f-env-ornek-dosyasi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
