# Ders 1.10.10 — staticcheck, golangci-lint

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**`go vet`** temel analiz sağlar; büyük projelerde **`staticcheck`** ve **`golangci-lint`** devreye girer.

| Araç | Rol |
|------|-----|
| [staticcheck](https://staticcheck.dev/) | Güçlü tek analyzer suite (SA*, S*, ST* kuralları) |
| [golangci-lint](https://golangci-lint.run/) | vet, staticcheck, errcheck, gosec vb. **bir arada** |

```bash
# staticcheck
go install honnef.co/go/tools/cmd/staticcheck@latest
staticcheck ./...

# golangci-lint
go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest
golangci-lint run ./...
```

`.golangci.yml` ile hangi linter'ların açık olacağını yapılandırırsın:

```yaml
linters:
  enable:
    - govet
    - staticcheck
    - errcheck
    - unused
    - gosimple
run:
  timeout: 5m
```

Analoji: `go vet` **tek güvenlik kapısı**; golangci-lint **tüm katların alarm sistemi** — farklı sensörler aynı panelde.

---

## 2. Neden Lazım?

- **Daha derin analiz**: Kullanılmayan kod, gereksiz assign, hatalı error check.
- **Tutarlı ekip standardı**: Tek config dosyası, herkes aynı kurallar.
- **Hız**: golangci-lint paralel ve cache kullanır.
- **Güvenlik**: `gosec` ile SQL injection, zayıf crypto uyarıları.

Açık kaynak Fiber projelerinde golangci-lint CI zorunluluğu yaygındır.

---

## 3. Nasıl Yapılır?

### staticcheck örneği

```go
// lintdemo/demo.go
package lintdemo

import "fmt"

var Kullanilmiyor = 42 // SA4006 unused

func HataYutuluyor() {
    fmt.Println("test")
    _ = fmt.Errorf("hata") // ST1005: error unused
}

func GereksizAtama(x int) int {
    x = x + 1 // SA4006: x never used after
    return x
}
```

```bash
staticcheck ./lintdemo/
```

### golangci-lint yapılandırması

Proje kökünde `.golangci.yml`:

```yaml
linters:
  enable:
    - errcheck
    - gosimple
    - govet
    - ineffassign
    - staticcheck
    - unused

issues:
  exclude-rules:
    - path: _test\.go
      linters:
        - errcheck
```

### Makefile hedefi

```makefile
.PHONY: lint
lint:
	golangci-lint run ./...
	go vet ./...
```

### errcheck — sık yakalanan sorun

```go
resp, err := http.Get(url)
defer resp.Body.Close() // errcheck: Close error ignored
```

Düzeltme:

```go
defer func() {
    _ = resp.Body.Close()
}()
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `lintdemo` paketinde yukarıdaki problemli kodu yaz.
2. `staticcheck ./lintdemo/` çıktısını incele.
3. `.golangci.yml` oluştur; `golangci-lint run` çalıştır.
4. Tüm uyarıları düzelt; linter temiz geçene kadar tekrarla.
5. `_test.go` için exclude kuralının işlediğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Tüm linter'ları açmak | Gürültü, yavaşlık | İhtiyaca göre enable list |
| Linter versiyonu sabitlememek | CI/local fark | `go install ...@vX.Y.Z` |
| Uyarıyı `#nolint` ile susturmak | Gerçek bug gizlenir | Gerekçeli, dar kapsamlı |
| Vendor'ı lint'lemek | Üçüncü parti gürültü | `skip-dirs` / exclude |
| Sadece IDE lint | CI bypass | Pipeline'da zorunlu |

---

## 6. Mini Quiz

**S1:** staticcheck ile go vet arasındaki fark nedir?  
**S2:** `.golangci.yml` ne işe yarar?  
**S3:** `errcheck` ne arar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** staticcheck daha geniş kural seti; vet Go ile gelir, daha sınırlı.  
**C2:** golangci-lint'in hangi linter'ları nasıl koşacağını yapılandırır.  
**C3:** Ignore edilen `error` dönüş değerlerini (unchecked error).

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Projene `.golangci.yml` ekle; en az 5 linter enable et.
- CI script'ine `golangci-lint run` adımı yaz (bash veya GitHub Actions snippet).
- Bir `#nolint` kullanımı için gerekçeli yorum satırı örneği göster.
- Commit mesajı: `ders 1.10.10: golangci-lint yapilandirmasi`

---

## Sonraki Ders

→ [Ders 1.10.11 — go doc — go tool doc yerine (Go 1.26)](10-11-go-doc-go-tool-doc-yerine-go-1-26.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
