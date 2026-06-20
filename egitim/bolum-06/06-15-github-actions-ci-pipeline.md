# Ders 6.15 — GitHub Actions CI Pipeline

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 6.9, 6.13, 6.14

---

## 1. Bu Nedir?

**GitHub Actions**, repodaki olaylara (push, PR) tepki veren CI/CD otomasyonudur. `.github/workflows/` altındaki YAML dosyaları pipeline tanımlar.

```
PR açıldı → GitHub Actions
    ├── Job: lint
    ├── Job: test (-race)
    ├── Job: coverage gate
    └── Job: integration (Docker)
         ↓
    Hepsi yeşil → merge mümkün
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- "Benim makinemde çalışıyor" sorununu ortadan kaldırır
- Her PR'da otomatik kalite kapısı
- Coverage, lint, security scan artefact'ları
- Deploy pipeline'ının temeli (Bölüm 7)

---

## 3. Nasıl Yapılır?

### Tam CI workflow

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

env:
  GO_VERSION: "1.26.4"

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
          version: v1.62.2
          args: --timeout=5m

  test:
    name: Test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true

      - name: Run tests
        run: go test ./... -race -count=1 -timeout=10m -coverprofile=coverage.out -covermode=atomic

      - name: Coverage check
        run: |
          total=$(go tool cover -func=coverage.out | grep total | awk '{print $3}' | tr -d '%')
          echo "Total coverage: ${total}%"
          awk -v c="$total" 'BEGIN { if (c+0 < 80) exit 1 }'

      - name: Upload coverage
        uses: actions/upload-artifact@v4
        with:
          name: coverage
          path: coverage.out

  integration:
    name: Integration
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true

      - name: Run integration tests
        run: go test ./... -tags=integration -count=1 -timeout=15m

  build:
    name: Build
    runs-on: ubuntu-latest
    needs: [test]
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-go@v5
        with:
          go-version: ${{ env.GO_VERSION }}
          cache: true

      - name: Build binary
        run: CGO_ENABLED=0 go build -o bin/api ./cmd/api

      - name: Upload binary
        uses: actions/upload-artifact@v4
        with:
          name: api-binary
          path: bin/api
```

### Branch protection

GitHub repo Settings → Branches → `main`:
- Require status checks: `Lint`, `Test`, `Integration`
- Require PR review

### Cache optimizasyonu

```yaml
- uses: actions/setup-go@v5
  with:
    go-version: "1.26.4"
    cache: true
    cache-dependency-path: go.sum
```

### Matrix test — çoklu Go versiyonu

```yaml
strategy:
  matrix:
    go-version: ["1.25.0", "1.26.4"]
```

### PR yorumuna coverage badge

```yaml
- name: Coverage report
  uses: irongut/CodeCoverageSummary@v1.3.0
  with:
    filename: coverage.out
    badge: true
    fail_below_min: true
    format: markdown
    minimum_coverage: 80
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `.github/workflows/ci.yml` dosyasını repoya ekle.
2. PR aç ve tüm job'ların yeşil geçtiğini doğrula.
3. Bilerek fail eden test commit'le; CI'nın kırmızı olduğunu gör.
4. Notları `notlarim/6.15.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Secret'ları workflow'a hardcode | GitHub Secrets kullan |
| Integration job Docker'sız | `services: postgres` veya DinD |
| `-race` timeout | `timeout: 10m` artır |
| Cache invalid | `go.sum` değişince otomatik yenilenir |
| Her push'ta deploy | `main` only + environment gate |

---

## 6. Mini Quiz

**S1:** `needs: [test]` ne yapar?  
**S2:** `-race` CI'da neden önemli?  
**S3:** Artifact ne işe yarar?  
**S4:** Branch protection ne sağlar?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Job bağımlılığı; test fail ise build çalışmaz.  
**C2:** Concurrency bug'ları PR merge öncesi yakalanır.  
**C3:** Build çıktısı, coverage dosyası gibi dosyaları saklar/indirir.  
**C4:** CI geçmeden main'e merge engellenir.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** CI'ya `e2e` job ekle (docker compose up + `go test -tags=e2e`). `workflow_dispatch` ile manuel tetikleme ekle. README'ye CI badge: `![CI](https://github.com/user/repo/actions/workflows/ci.yml/badge.svg)`.

---

## Sonraki Ders

→ [Ders 6.16 — Dependabot / `govulncheck` — güvenlik taraması](06-16-dependabot-govulncheck-guvenlik-taramasi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
