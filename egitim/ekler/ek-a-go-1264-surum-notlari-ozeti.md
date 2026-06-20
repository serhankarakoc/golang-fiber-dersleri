# Ek A — Go 1.26.4 Sürüm Notları Özeti

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 1

---

## 1. Bu Nedir?

**Go 1.26.4**, bu eğitimin hedef Go sürümüdür. 1.26 serisi performans, toolchain ve standart kütüphane iyileştirmeleri getirir. Patch sürüm (`.4`) güvenlik ve bug fix içerir.

---

## 2. Neden Lazım?

- Eğitim kodu ile lokal ortam uyumu
- CI/CD'de sabit Go versiyonu
- Yeni özellikleri bilinçli kullanmak

---

## 3. Referans — Öne Çıkanlar

### Toolchain

```powershell
go version   # go1.26.4 windows/amd64
```

`go.mod` toolchain direktifi:

```go
module github.com/kullanici/taskflow

go 1.26.4
```

### Performans (1.26 genel)

- GC ve scheduler iyileştirmeleri
- `slices` ve `maps` paketleri olgun
- Profile-guided optimization (PGO) desteği devam

### GOMEMLIMIT (1.19+, hâlâ kritik)

```powershell
$env:GOMEMLIMIT="450MiB"
```

Container ortamında OOMKill önleme — Bölüm 9.18.

### `go vet` ve `govulncheck`

```powershell
go vet ./...
govulncheck ./...
```

### slices/maps yardımcıları

```go
import "slices"

ids := []uuid.UUID{...}
slices.SortFunc(ids, func(a, b uuid.UUID) int {
    return strings.Compare(a.String(), b.String())
})
contains := slices.Contains(ids, targetID)
```

### context ve cancel

```go
ctx, cancel := context.WithTimeout(c.Context(), 5*time.Second)
defer cancel()
```

Fiber v3 handler'da `c.Context()` request context döner.

### Hata yönetimi (Go 1.20+ errors.Join)

```go
return errors.Join(err1, err2)
```

### Test

```powershell
go test ./... -race -count=1
```

---

## 4. Hızlı Kurulum

```powershell
# Windows — resmi installer veya winget
winget install GoLang.Go

# Doğrula
go version
go env GOPATH GOROOT
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Eski Go ile 1.26 syntax | `go mod` toolchain güncelle |
| GOPATH modu | Go modules (`go mod init`) |
| Patch güncellemeyi atlama | `go1.26.4` security patch |
| `internal` paket dışarıdan import | Modül yapısına uy |

---

## 6. Mini Quiz

**S1:** Patch sürüm (`.4`) ne içerir?

**S2:** `go.mod`'da `go 1.26.4` ne sağlar?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Bug ve güvenlik düzeltmeleri; API değişmez.

**C2:** Minimum Go versiyonu; uyumsuz özellik kullanımını engeller.

</details>

---

## 7. Ödev

Lokal `go version` çıktısını `notlarim/go-version.txt`'e kaydet; 1.26.4 değilse güncelle.

---

## Sonraki Ek

→ [Ek B — Fiber v3 API migration referansı](ek-b-fiber-v3-api-migration-referansi-v2-v3-tam-tablo.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
