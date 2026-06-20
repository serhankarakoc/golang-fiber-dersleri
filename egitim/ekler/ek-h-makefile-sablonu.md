# Ek H — Makefile Şablonu (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.3

---

## 1. Bu Nedir?

TaskFlow projesi için kopyala-yapıştır **Makefile**. Lokal geliştirme, test, migration ve Docker komutlarını tek yerden çalıştırır.

---

## 2. Neden Lazım?

- `go run ./cmd/api` yerine `make run` — standart
- Yeni geliştirici onboarding hızlanır
- CI ile aynı hedefler (tutarlılık)

---

## 3. Tam Şablon

Aşağıdaki içeriği proje köküne `Makefile` olarak kaydet:

```makefile
# TaskFlow Makefile — Go 1.26.4 + Fiber v3
.PHONY: help run build test test-cover test-integration lint migrate-up migrate-down migrate-create docker-up docker-down clean

# Varsayılan
.DEFAULT_GOAL := help

# Ortam
APP_NAME        := taskflow
MAIN_PATH       := ./cmd/api
BINARY          := bin/$(APP_NAME)
DATABASE_URL    ?= postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable
MIGRATE_PATH    := migrations

## help: Bu yardım mesajını göster
help:
	@echo "TaskFlow Makefile hedefleri:"
	@grep -E '^## ' $(MAKEFILE_LIST) | sed 's/## /  /'

## run: Uygulamayı lokalde çalıştır
run:
	go run $(MAIN_PATH)

## build: Binary derle
build:
	@mkdir -p bin
	CGO_ENABLED=0 go build -ldflags="-s -w" -o $(BINARY) $(MAIN_PATH)
	@echo "Binary: $(BINARY)"

## test: Tüm unit testler
test:
	go test ./... -count=1 -race -timeout=5m

## test-cover: Coverage raporu
test-cover:
	go test ./... -coverprofile=coverage.out -count=1
	go tool cover -html=coverage.out -o coverage.html
	@echo "Rapor: coverage.html"

## test-integration: Integration testler
test-integration:
	go test ./test/integration/... -tags=integration -count=1 -timeout=10m

## lint: golangci-lint çalıştır
lint:
	golangci-lint run ./...

## vet: go vet
vet:
	go vet ./...

## vuln: Güvenlik taraması
vuln:
	govulncheck ./...

## tidy: go mod tidy
tidy:
	go mod tidy

## migrate-up: Migration uygula
migrate-up:
	migrate -path $(MIGRATE_PATH) -database "$(DATABASE_URL)" up

## migrate-down: Son migration geri al
migrate-down:
	migrate -path $(MIGRATE_PATH) -database "$(DATABASE_URL)" down 1

## migrate-create: Yeni migration (kullanım: make migrate-create NAME=add_foo)
migrate-create:
	@test -n "$(NAME)" || (echo "NAME gerekli: make migrate-create NAME=add_foo" && exit 1)
	migrate create -ext sql -dir $(MIGRATE_PATH) -seq $(NAME)

## docker-up: Docker Compose başlat
docker-up:
	docker compose up -d --build

## docker-down: Docker Compose durdur
docker-down:
	docker compose down

## docker-logs: API logları
docker-logs:
	docker compose logs -f api

## clean: Derleme artefaktlarını sil
clean:
	rm -rf bin/ coverage.out coverage.html

## dev: Hot reload (air kuruluysa)
dev:
	air -c .air.toml
```

### Windows notu

Make GNU Make gerektirir. Alternatifler:
- Git Bash / WSL
- `go-task` (Taskfile.yml)
- PowerShell script: `scripts/dev.ps1`

---

## 4. Dene

```powershell
make help
make run
make test
make migrate-up
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Windows'ta make yok | WSL veya go install task |
| DATABASE_URL boş | `.env` export veya `make migrate-up DATABASE_URL=...` |
| Tab vs space | Makefile'da **tab** zorunlu (recipe satırları) |

---

## 6. Mini Quiz

**S1:** `.PHONY` ne işe yarar?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hedef dosya adıyla çakışmayı önler; her zaman recipe çalışır.

</details>

---

## 7. Ödev

Makefile'ı TaskFlow reposuna ekle; README'de `make help` çıktısını göster.

---

## Sonraki Ek

→ [Ek I — `.golangci.yml` şablonu](ek-i-golangciyml-sablonu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
