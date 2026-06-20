# Ek J — GitHub Actions CI Şablonu (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.19

---

## 1. Bu Nedir?

TaskFlow için tam **`.github/workflows/ci.yml`** şablonu: lint, test, build, güvenlik taraması.

---

## 2. Neden Lazım?

- Her PR otomatik kontrol
- Portfolyo projesinde profesyonel görünüm
- Makefile/Ek I/Ek H ile uyumlu pipeline

---

## 3. Tam Şablon

Dosya: `.github/workflows/ci.yml`

```yaml
name: TaskFlow CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

env:
  GO_VERSION: "1.26.4"
  DATABASE_URL: postgres://test:test@localhost:5432/taskflow_test?sslmode=disable
  JWT_SECRET: ci-test-secret-min-32-characters-long
  REDIS_URL: redis://localhost:6379/0

jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true
      - name: golangci-lint
        uses: golangci/golangci-lint-action@v6
        with:
          version: latest
          args: --timeout=5m

  test:
    name: Test
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: taskflow_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd "pg_isready -U test -d taskflow_test"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true
      - name: Install migrate
        run: go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
      - name: Run migrations
        run: migrate -path migrations -database "${{ env.DATABASE_URL }}" up
      - name: Unit tests
        run: go test ./... -race -count=1 -coverprofile=coverage.out -timeout=10m
      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          files: coverage.out
          fail_ci_if_error: false

  security:
    name: Security Scan
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
      - name: govulncheck
        run: |
          go install golang.org/x/vuln/cmd/govulncheck@latest
          govulncheck ./...
      - name: go vet
        run: go vet ./...

  build:
    name: Build
    runs-on: ubuntu-latest
    needs: [lint, test, security]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true
      - name: Build binary
        run: CGO_ENABLED=0 go build -ldflags="-s -w" -o bin/taskflow ./cmd/api
      - name: Upload artifact
        uses: actions/upload-artifact@v4
        with:
          name: taskflow-${{ github.sha }}
          path: bin/taskflow
          retention-days: 7

  docker:
    name: Docker Build
    runs-on: ubuntu-latest
    needs: [build]
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - name: Build image
        run: docker build -t taskflow:${{ github.sha }} .
```

### Branch protection önerisi

- Required checks: `Lint`, `Test`, `Security Scan`, `Build`
- Require PR review: 1

---

## 4. Dene

Push sonrası GitHub Actions sekmesinde yeşil pipeline.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Migration unutulur | test job'da `migrate up` |
| Secret commit | `env:` ile CI test secret |
| Cache yok → yavaş | `actions/setup-go` cache: true |

---

## 7. Ödev

CI workflow ekle + README badge.

---

## Sonraki Ek

→ [Ek K — Faydalı kaynaklar](ek-k-faydali-kaynaklar-ve-dokumantasyon-linkleri.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
