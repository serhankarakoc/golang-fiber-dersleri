# Ders 1.10.6 — Test artifact desteği (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

Go **1.26** ile `testing` paketine **`ArtifactDir()`** metodu eklendi. Testler, grafik, HTML rapor, debug dump gibi **çıktı dosyalarını (artifact)** güvenli bir dizine yazabilir.

```go
func TestGrafikUret(t *testing.T) {
    dir := t.ArtifactDir()
    path := filepath.Join(dir, "grafik.svg")
    if err := os.WriteFile(path, []byte("<svg>...</svg>"), 0644); err != nil {
        t.Fatal(err)
    }
}
```

- **`-artifacts` bayrağı yoksa**: Geçici dizin kullanılır; test bitince silinir.
- **`-artifacts` ile**: Dosyalar `-outputdir` altında kalıcı olarak saklanır; CI artifact upload için idealdir.

Her test ve subtest **kendi benzersiz dizinine** sahiptir; aynı test içinde `ArtifactDir()` tekrar çağrılsa aynı yolu döner.

Analoji: Test sonucu sadece PASS/FAIL değil; sınav kağıdının yanına **ek proje dosyası** koymak — `-artifacts` ile öğretmen (CI) o dosyayı arşivler.

---

## 2. Neden Lazım?

Önceki pratikte testler geçici dosya yollarını elle yönetirdi (`t.TempDir()` veya `os.CreateTemp`). Sorunlar:

- CI'da başarısız testin görsel kanıtını indirmek zordu.
- Subtest'ler birbirinin dosyasını ezebilirdi.
- Profil/rapor dosyalarının nereye gittiği standart değildi.

Go 1.26 ile:

- **`go test -artifacts`**: Artifact'ları bilinçli olarak sakla.
- Test log'unda `=== ARTIFACTS TestAdi /path` satırı — CI log parse edebilir.
- `T`, `B`, `F` (fuzz) tiplerinin hepsinde mevcut.

Görsel regresyon, PDF/JSON snapshot, benchmark grafikleri için standart kalıp oluştu.

---

## 3. Nasıl Yapılır?

### Basit artifact testi

```go
// report/report_test.go
package report

import (
    "os"
    "path/filepath"
    "testing"
)

func TestHTMLOzetYaz(t *testing.T) {
    dir := t.ArtifactDir()
    html := []byte(`<!DOCTYPE html><html><body><h1>Ozet</h1></body></html>`)

    out := filepath.Join(dir, "ozet.html")
    if err := os.WriteFile(out, html, 0644); err != nil {
        t.Fatalf("yazma hatasi: %v", err)
    }

    info, err := os.Stat(out)
    if err != nil {
        t.Fatal(err)
    }
    if info.Size() == 0 {
        t.Error("artifact bos")
    }
}
```

### Subtest artifact'ları

```go
func TestCokluArtifact(t *testing.T) {
    cases := []string{"a", "b"}
    for _, c := range cases {
        t.Run(c, func(t *testing.T) {
            dir := t.ArtifactDir() // subtest'e ozel dizin
            _ = os.WriteFile(filepath.Join(dir, "data.txt"), []byte(c), 0644)
        })
    }
}
```

### CLI kullanımı

```bash
# Artifact'lar calisma dizininde kalir
go test -artifacts -v ./report/

# Belirli output dizini
go test -artifacts -outputdir=./test-output -v ./report/

# CI: test-output/ klasorunu artifact olarak yukle
```

### t.TempDir() ile karşılaştırma

| | `t.TempDir()` | `t.ArtifactDir()` |
|---|---------------|-------------------|
| Amaç | Geçici test dosyası | Saklanabilir test çıktısı |
| `-artifacts` | Etkilemez | Kalıcı dizin seçer |
| CI entegrasyonu | Manuel | Standart log satırı |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `report` paketinde yukarıdaki HTML artifact testini yaz.
2. `go test -v ./report/` — artifact geçici, test sonrası silinir.
3. `go test -artifacts -outputdir=./artifacts -v ./report/` çalıştır.
4. `./artifacts` altında `ozet.html` dosyasını bul; log'da `=== ARTIFACTS` satırını ara.
5. İki subtest'li test yaz; her birinin ayrı alt dizinde dosya ürettiğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| `-artifacts` olmadan CI'da dosya aramak | Geçici dizin silinmiş | `-artifacts -outputdir=...` |
| Parent test dizinine child yazmak | Karışık çıktı | Her subtest kendi `ArtifactDir()` |
| Büyük binary'leri artifact'a koymak | CI disk/ süre | Sadece debug gereken minimal dosya |
| Mutlak path hard-code | Taşınmaz | `filepath.Join(t.ArtifactDir(), ...)` |
| Artifact'ı assertion yerine kullanmak | Test otomatik doğrulanmaz | Dosya + kod içi assert birlikte |

---

## 6. Mini Quiz

**S1:** `ArtifactDir()` hangi Go sürümünde eklendi?  
**S2:** `-artifacts` bayrağı ne yapar?  
**S3:** Aynı testte iki kez `ArtifactDir()` çağrılırsa ne olur?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go 1.26.  
**C2:** Test çıktı dosyalarını `-outputdir` altında kalıcı saklar; log'a yol yazar.  
**C3:** Aynı dizin yolu döner.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Basit JSON rapor üreten test yaz; `-artifacts` ile CI simülasyonu yap (klasörü zip'le).
- Benchmark sonucunu metin dosyasına yazan `BenchmarkXxx` + artifact kombinasyonu dene.
- `t.TempDir()` kullanan eski testi `ArtifactDir()` ile güncelle; farkı dokümante et.
- Commit mesajı: `ders 1.10.6: go 1.26 test artifact ornegi`

---

## Sonraki Ders

→ [Ders 1.10.7 — go fix — modernizasyon aracı, 20+ analyzer](10-07-go-fix-modernizasyon-araci-20-analyzer.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
