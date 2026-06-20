# Ek I — `.golangci.yml` Şablonu (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.19

---

## 1. Bu Nedir?

**golangci-lint** yapılandırma dosyası. TaskFlow için üretim kalitesinde lint kuralları.

---

## 2. Neden Lazım?

- Tutarlı kod stili
- Yaygın Go hatalarını erken yakala
- CI'da otomatik enforce

---

## 3. Tam Şablon

```yaml
# .golangci.yml — TaskFlow
run:
  timeout: 5m
  tests: true
  modules-download-mode: readonly

linters:
  enable:
    - errcheck        # Hata dönüşlerini kontrol et
    - gosimple        # Basitleştirme önerileri
    - govet           # go vet
    - ineffassign     # Kullanılmayan atamalar
    - staticcheck     # Gelişmiş statik analiz
    - unused          # Kullanılmayan kod
    - misspell        # Yazım hataları
    - unconvert       # Gereksiz tip dönüşümü
    - gocritic        # Kod kalitesi
    - bodyclose       # HTTP body kapatma
    - noctx           # context olmadan HTTP
    - errorlint       # errors.Is/As kullanımı
    - exportloopref   # Loop variable capture
    - gosec           # Güvenlik (seçici)
    - revive          # Lint kuralları
    - copyloopvar     # Go 1.22+ loop var
  disable:
    - exhaustive      # Enum switch — gürültülü olabilir

linters-settings:
  errcheck:
    check-type-assertions: true
    check-blank: true
  govet:
    enable-all: true
    disable:
      - fieldalignment  # Performans — opsiyonel
  gocritic:
    enabled-tags:
      - diagnostic
      - style
      - performance
  gosec:
    excludes:
      - G104  # Bilinçli ignore edilen err
  revive:
    rules:
      - name: exported
        arguments: ["checkPrivateReceivers"]
      - name: var-naming
      - name: error-return
      - name: error-naming
  staticcheck:
    checks: ["all"]

issues:
  exclude-rules:
    - path: _test\.go
      linters:
        - gosec
        - errcheck
    - path: migrations/
      linters:
        - gosec
  max-issues-per-linter: 50
  max-same-issues: 10

output:
  formats:
    - format: colored-line-number
  sort-results: true
```

### Kurulum

```powershell
go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest
golangci-lint run ./...
```

---

## 4. Dene

```powershell
make lint
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Çok fazla linter → yavaş | Başlangıç seti yukarıdaki gibi |
| Test dosyasında gosec gürültü | exclude-rules |
| CI'da lint yok | Ek J CI şablonu |

---

## 7. Ödev

`.golangci.yml` ekle; `golangci-lint run` yeşil olsun.

---

## Sonraki Ek

→ [Ek J — GitHub Actions CI şablonu](ek-j-github-actions-ci-sablonu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
