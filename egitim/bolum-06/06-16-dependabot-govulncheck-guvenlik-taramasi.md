# Ders 6.16 — Dependabot / `govulncheck` — Güvenlik Taraması

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.15

---

## 1. Bu Nedir?

**Bağımlılık güvenliği**, üçüncü parti paketlerdeki bilinen CVE'leri (Common Vulnerabilities and Exposures) takip etmeyi kapsar.

İki ana araç:

| Araç | Görev |
|------|-------|
| **Dependabot** | GitHub'da otomatik dependency update PR'ları |
| **govulncheck** | Go modüllerinde bilinen güvenlik açığı taraması |

```
go.mod bağımlılıkları → govulncheck → CVE raporu
GitHub repo → Dependabot → "bump golang.org/x/crypto" PR
```

---

## 2. Neden Lazım?

- `jwt` kütüphanesindeki imza bypass CVE'si
- `golang.org/x/crypto` SSH zafiyeti
- Transitive dependency (dolaylı) açıkları

Sızıntı haberlerinde sık görülen kök neden: **güncellenmemiş bağımlılık**. CI'da otomatik tarama şart.

---

## 3. Nasıl Yapılır?

### govulncheck kurulum ve kullanım

```powershell
go install golang.org/x/vuln/cmd/govulncheck@latest
govulncheck ./...
```

Örnek çıktı:

```
Vulnerability #1: GO-2025-0123
  Affected module: golang.org/x/crypto@v0.24.0
  Fix: Upgrade to v0.31.0
  Found in: myapp/internal/auth/jwt.go:42
```

JSON rapor:

```powershell
govulncheck -json ./... > vuln-report.json
```

### CI entegrasyonu

```yaml
# .github/workflows/security.yml
name: Security

on:
  push:
    branches: [main]
  pull_request:
  schedule:
    - cron: "0 6 * * 1"   # Her Pazartesi 06:00 UTC

jobs:
  govulncheck:
    name: govulncheck
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-go@v5
        with:
          go-version: "1.26.4"

      - name: Run govulncheck
        run: |
          go install golang.org/x/vuln/cmd/govulncheck@latest
          govulncheck ./...

  dependency-review:
    name: Dependency Review
    runs-on: ubuntu-latest
    if: github.event_name == 'pull_request'
    steps:
      - uses: actions/checkout@v4
      - uses: actions/dependency-review-action@v4
        with:
          fail-on-severity: high
```

### Dependabot yapılandırması

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "gomod"
    directory: "/"
    schedule:
      interval: "weekly"
      day: "monday"
    open-pull-requests-limit: 5
    groups:
      golang-org:
        patterns:
          - "golang.org/*"
      fiber:
        patterns:
          - "github.com/gofiber/*"

  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

### go.mod güncelleme

```powershell
go get -u golang.org/x/crypto@latest
go mod tidy
go test ./...
govulncheck ./...
```

### OSV Scanner (alternatif)

```powershell
# Docker ile
docker run --rm -v ${PWD}:/src ghcr.io/google/osv-scanner:latest -r /src
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-6-16 -Force
cd alistirmalar/ders-6-16
go mod init ders-6-16
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Güvenlik Taraması** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Dependabot PR'larını ignore | Haftalık review ritüeli |
| Sadece direct dependency | govulncheck transitive de tarar |
| CVE fix breaking change | Changelog oku; test suite koş |
| govulncheck DB eski | `@latest` kur; CI cache yenile |
| False positive panik | Resmi Go security bulletin doğrula |

---

## 6. Mini Quiz

**S1:** govulncheck ne tarar?  
**S2:** Dependabot ne üretir?  
**S3:** Transitive dependency nedir?  
**S4:** `schedule: cron` workflow ne sağlar?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go modül grafiğindeki bilinen CVE'leri (Go vulnerability DB).  
**C2:** Bağımlılık güncelleme PR'ları (semver-aware).  
**C3:** Sizin doğrudan import etmediğiniz ama bağımlılığınızın kullandığı paket.  
**C4:** Haftalık otomatik tarama; yeni CVE'ler push olmadan yakalanır.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Security workflow + Dependabot kur. README'ye "Güvenlik" bölümü: govulncheck nasıl çalıştırılır, CVE bulununca ne yapılır (upgrade, risk kabul, issue aç).

---

## Sonraki Ders

→ [Bölüm 7 — Üretim Ortamına Hazırlık: Ders 7.1 — 12-factor app](../bolum-07/07-01-12-factor-app-prensipleri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
