# Ders 6.14 — Pre-commit Hook — Format + Lint + Test

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.13

---

## 1. Bu Nedir?

**Pre-commit hook**, `git commit` komutu çalışmadan **hemen önce** otomatik kontroller çalıştıran Git kancasıdır:

```
git commit
    ↓
pre-commit hook
    ├── gofmt / goimports
    ├── golangci-lint
    └── go test (kısa)
    ↓
Hepsi geçerse → commit oluşur
Biri fail → commit iptal
```

Hatalı kodu repoya girmesini **commit anında** engeller.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

- CI'da 10 dakika bekleyip lint fail almak yerine 30 saniyede lokal yakalama
- "go fmt unutuldu" PR yorumlarını ortadan kaldırma
- Takım standardını zorunlu kılma (hook bypass edilebilir ama kültür oluşturur)

Shift-left: kalite kontrolünü en sola (geliştirici makinesi) taşımak.

---

## 3. Nasıl Yapılır?

### pre-commit framework (önerilen)

```powershell
pip install pre-commit
# veya: scoop install pre-commit
```

`.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: go-fmt
        name: go fmt
        entry: gofmt -w -l .
        language: system
        types: [go]
        pass_filenames: false

      - id: go-imports
        name: goimports
        entry: goimports -w
        language: system
        types: [go]

      - id: go-vet
        name: go vet
        entry: go vet ./...
        language: system
        pass_filenames: false

      - id: golangci-lint
        name: golangci-lint
        entry: golangci-lint run ./...
        language: system
        pass_filenames: false

      - id: go-test-short
        name: go test (short)
        entry: go test ./... -short -count=1
        language: system
        pass_filenames: false
```

Kurulum:

```powershell
pre-commit install
pre-commit run --all-files   # ilk test
```

### Ham Git hook (alternatif)

`.git/hooks/pre-commit` (executable):

```bash
#!/bin/sh
set -e

echo "==> gofmt"
unformatted=$(gofmt -l .)
if [ -n "$unformatted" ]; then
  echo "gofmt gerekli:" $unformatted
  exit 1
fi

echo "==> golangci-lint"
golangci-lint run ./...

echo "==> go test"
go test ./... -short -count=1 -timeout 2m

echo "==> OK"
```

Windows'ta pre-commit framework veya `husky` + PowerShell script tercih edilir.

### PowerShell pre-commit script

```powershell
# scripts/pre-commit.ps1
$ErrorActionPreference = "Stop"

Write-Host "==> gofmt check"
$fmt = gofmt -l .
if ($fmt) { throw "gofmt gerekli: $fmt" }

Write-Host "==> golangci-lint"
golangci-lint run ./...

Write-Host "==> go test -short"
go test ./... -short -count=1 -timeout 2m

Write-Host "==> pre-commit OK"
```

### Hız optimizasyonu

| Kontrol | Süre | Strateji |
|---------|------|----------|
| gofmt | ~1s | Sadece staged `.go` |
| lint | ~10-30s | `--new-from-rev=HEAD` |
| test | ~5-60s | `-short` only |

```yaml
# Sadece değişen paketler
entry: go test ./... -short -count=1
# pre-commit'in files hook ile birleştir
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. `.pre-commit-config.yaml` oluştur ve `pre-commit install` çalıştır.
2. Bilerek gofmt bozuk dosya commit etmeyi dene; hook'un engellediğini gör.
3. `--no-verify` ile bypass'ın mümkün olduğunu doğrula (acil durum).
4. Notları `notlarim/6.14.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Hook çok yavaş → dev bypass | `-short` test; lint sadece staged |
| Hook repoda paylaşılmıyor | pre-commit config commit'le |
| Windows path sorunları | pre-commit framework kullan |
| Integration test hook'ta | Sadece birim test; integration CI'da |
| goimports kurulu değil | README'de kurulum adımı |

---

## 6. Mini Quiz

**S1:** Pre-commit hook ne zaman çalışır?  
**S2:** `git commit --no-verify` ne yapar?  
**S3:** Hook'ta neden `-short` test?  
**S4:** pre-commit config neden repoda olmalı?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `git commit` öncesi, commit mesajı girildikten sonra.  
**C2:** Hook'ları atlar; acil durum bypass (dikkatli kullan).  
**C3:** Integration/E2E yavaş; hızlı feedback için birim test yeterli.  
**C4:** Tüm takım aynı kontrolleri otomatik alır; `.git/hooks` paylaşılmaz.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** Pre-commit + Makefile `setup-dev` hedefi: hook kur, golangci-lint kur, `go mod download`. README'ye "İlk kurulum" bölümü ekle.

---

## Sonraki Ders

→ [Ders 6.15 — GitHub Actions CI pipeline](06-15-github-actions-ci-pipeline.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
