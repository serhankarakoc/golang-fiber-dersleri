# Ders 8.19 — GitHub Actions CI

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.18

---

## 1. Bu Nedir?

**CI (Continuous Integration)**, her push/PR'da otomatik build, test ve lint çalıştırır.

TaskFlow pipeline:

```
push/PR → lint → test → build → (opsiyonel) integration test
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- Kırık kod main'e girmez
- Takım standardı otomatik uygulanır
- Coverage ve lint raporu PR'da görünür
- Deploy öncesi güven kapısı

---

## 3. Nasıl Yapılır?

### `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

env:
  GO_VERSION: "1.26.4"

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
      - name: golangci-lint
        uses: golangci/golangci-lint-action@v6
        with:
          version: latest

  test:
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
          --health-cmd pg_isready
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
      - name: Run migrations
        env:
          DATABASE_URL: postgres://test:test@localhost:5432/taskflow_test?sslmode=disable
        run: |
          go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
          migrate -path migrations -database "$DATABASE_URL" up
      - name: Unit tests
        run: go test ./... -race -count=1 -coverprofile=coverage.out
      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          files: coverage.out
        continue-on-error: true

  build:
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
      - name: Build
        run: CGO_ENABLED=0 go build -o bin/taskflow ./cmd/api
      - name: Upload artifact
        uses: actions/upload-artifact@v4
        with:
          name: taskflow-binary
          path: bin/taskflow
```

### Branch protection

GitHub repo → Settings → Branches → main:
- Require status checks: `lint`, `test`, `build`
- Require PR review

### PR badge

README'ye ekle:

```markdown
![CI](https://github.com/kullanici/taskflow/actions/workflows/ci.yml/badge.svg)
```

### Secret yönetimi

CI'da **asla** gerçek `JWT_SECRET` commit etme. Test için:

```yaml
env:
  JWT_SECRET: ci-test-secret-min-32-characters-long
  DATABASE_URL: postgres://test:test@localhost:5432/taskflow_test?sslmode=disable
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Workflow dosyasını commit et; Actions sekmesinde çalışsın.
2. Bilerek lint hatası ekle → CI kırmızı.
3. Düzelt → yeşil.
4. PR aç; status check'lerin göründüğünü doğrula.
5. Coverage raporunu incele.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Lokalde geçen CI'da patlar | Aynı Go versiyonu; service container kullan |
| Migration CI'da unutulur | Test job'da `migrate up` |
| `go test ./...` timeout | Integration için ayrı job + timeout |
| Cache olmadan yavaş CI | `actions/cache` ile Go mod cache |
| Secret'ı workflow'a yazmak | GitHub Secrets kullan |

---

## 6. Mini Quiz

**S1:** CI'da neden PostgreSQL service container?

**S2:** `needs: [lint, test]` ne yapar?

**S3:** `CGO_ENABLED=0` build'de neden?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Integration test gerçek DB gerektirir.

**C2:** Build job lint ve test bitene kadar bekler.

**C3:** Statik binary; portable deploy artefaktı.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Tam CI workflow + README badge. En az bir başarılı CI run screenshot'ı veya linki.

Commit: `ci: GitHub Actions pipeline (ders 8.19)`

---

## Sonraki Ders

→ [Ders 8.20 — Docker Compose ile çalıştırma](08-20-docker-compose-ile-calistirma.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
