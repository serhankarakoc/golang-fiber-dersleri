# Ders 6.13 — `golangci-lint` Yapılandırması

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.1–6.12

---

## 1. Bu Nedir?

**golangci-lint**, Go ekosistemindeki onlarca linter'ı tek araçta birleştirir: `staticcheck`, `govet`, `errcheck`, `gosec`, `revive` ve daha fazlası.

```
Kaynak kod → golangci-lint → Uyarı/hata listesi
```

Tek `go vet` yerine tutarlı, yapılandırılabilir kalite kapısı sağlar.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

| Sorun | golangci-lint |
|-------|---------------|
| Kullanılmayan import/değişken | `unused` linter |
| Ignore edilen error | `errcheck` |
| Güvenlik açığı (SQL injection) | `gosec` |
| Stil tutarsızlığı | `revive`, `gofmt` |
| Her geliştirici farklı standart | Tek `.golangci.yml` |

CI'da lint fail = merge engeli → kod tabanı zamanla bozulmaz.

---

## 3. Nasıl Yapılır?

### Kurulum

```powershell
# Windows (scoop/choco) veya binary
go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest
golangci-lint --version
```

### `.golangci.yml` — Fiber API projesi

```yaml
# .golangci.yml
run:
  timeout: 5m
  tests: true

linters:
  enable:
    - errcheck
    - gosimple
    - govet
    - ineffassign
    - staticcheck
    - unused
    - gosec
    - revive
    - bodyclose
    - noctx
    - errorlint
    - gocritic

linters-settings:
  revive:
    rules:
      - name: exported
        disabled: false
      - name: error-return
      - name: var-naming
  gosec:
    excludes:
      - G104 # bilinçli ignore için dikkatli kullan

issues:
  exclude-rules:
    - path: _test\.go
      linters:
        - gosec
        - errcheck
    - path: internal/mocks/
      linters:
        - revive

  max-issues-per-linter: 0
  max-same-issues: 0
```

### Çalıştırma

```powershell
golangci-lint run ./...
golangci-lint run --fix ./...   # otomatik düzeltilebilir sorunlar
```

### Makefile

```makefile
.PHONY: lint
lint:
	golangci-lint run ./...

lint-fix:
	golangci-lint run --fix ./...
```

### Yaygın lint hataları ve düzeltme

**errcheck — error ignored:**

```go
// Hatalı
json.NewEncoder(w).Encode(data)

// Doğru
if err := json.NewEncoder(w).Encode(data); err != nil {
    return err
}
```

**bodyclose — HTTP response body:**

```go
resp, err := http.Get(url)
if err != nil {
    return err
}
defer resp.Body.Close()
```

**noctx — HTTP request without context:**

```go
req, err := http.NewRequestWithContext(ctx, "GET", url, nil)
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. Projeye `.golangci.yml` ekleyin.
2. `golangci-lint run ./...` çalıştırın; tüm uyarıları giderin.
3. `_test.go` için exclude rule'un çalıştığını doğrulayın.
4. Notları `notlarim/6.13.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Çok fazla linter → gürültü | Başlangıç: temel set, sonra genişlet |
| Lint'i sadece CI'da çalıştırmak | Pre-commit hook (Ders 6.14) |
| `--fix` ile kör uygulama | Diff'i review et |
| Eski golangci-lint versiyonu | CI'da sabit versiyon pin'le |
| Generated code lint | `skip-dirs` veya exclude path |

---

## 6. Mini Quiz

**S1:** golangci-lint tek linter mı?  
**S2:** `errcheck` ne yakalar?  
**S3:** `tests: true` ne yapar?  
**S4:** `max-issues-per-linter: 0` anlamı nedir?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; birden fazla linter'ı orchestrate eden meta araç.  
**C2:** Return edilen error'ların ignore edilmesini.  
**C3:** `_test.go` dosyalarını da lint kapsamına alır.  
**C4:** Herhangi bir linter uyarısı varsa exit code fail.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** `gosec` ile projede en az 1 güvenlik uyarısı bul ve düzelt (ör. hardcoded credential, zayıf random). Lint clean: `golangci-lint run ./...` exit 0.

---

## Sonraki Ders

→ [Ders 6.14 — Pre-commit hook — format + lint + test](06-14-pre-commit-hook-format-lint-test.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
