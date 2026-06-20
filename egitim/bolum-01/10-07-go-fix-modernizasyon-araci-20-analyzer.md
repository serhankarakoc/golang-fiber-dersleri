# Ders 1.10.7 — go fix — modernizasyon aracı, 20+ analyzer

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

Go **1.26** ile **`go fix`** komutu baştan yazıldı ve **modernizer** (modernleştirici) aracına dönüştü. Eski, çoğu artık geçersiz fixer'lar kaldırıldı; yerine `go vet` ile aynı analiz çerçevesini kullanan **20+ analyzer** geldi.

```bash
go fix ./...              # tum onerileri uygula
go fix -diff ./...        # degisiklikleri goster, yazma
go fix -fix=any ./...     # sadece belirli fixer
```

Tipik dönüşümler:

- `interface{}` → `any`
- Eski `for` / `strings` / `errors` kalıpları → modern API
- Benchmark: `for i := 0; i < b.N; i++` → `for b.Loop()`
- Slice/string optimizasyonları

Analoji: Kod tabanın **otomatik yenileme servisi** — davranışı değiştirmeden eski sözdizimini güncel Go idiom'larına taşır.

---

## 2. Neden Lazım?

- **Go sürüm yükseltmesi**: Yüzlerce dosyada elle arama-değiştirme riskli.
- **Tutarlılık**: Ekip genelinde aynı modern stil.
- **Güven**: Fixer'lar davranış değiştirmemeli; yine de diff review şart.
- **vet + fix birlik**: `go vet` uyarı verir, `go fix` otomatik düzeltir.

Legacy projelerde `interface{}`, eski hata kontrol kalıpları ve deprecated API'ler birikir. `go fix` tek komutla büyük temizlik başlatır.

---

## 3. Nasıl Yapılır?

### Eski kod örneği

```go
// legacy/util.go
package legacy

import "fmt"

func Yaz(v interface{}) {
    fmt.Println(v)
}

func ToplaListe(list []interface{}) interface{} {
    sum := 0
    for i := 0; i < len(list); i++ {
        sum += list[i].(int)
    }
    return sum
}
```

### go fix öncesi kontrol

```bash
go vet ./legacy/          # uyarılar
go fix -diff ./legacy/    # ne degisecek?
```

### go fix sonrası (örnek çıktı)

```go
package legacy

import "fmt"

func Yaz(v any) {
    fmt.Println(v)
}

func ToplaListe(list []any) any {
    sum := 0
    for i := range list {
        sum += list[i].(int)
    }
    return sum
}
```

> Not: Gerçek dönüşüm fixer listesine bağlıdır; `-diff` ile her zaman önce kontrol et.

### Benchmark modernizasyonu

```go
// once
func BenchmarkX(b *testing.B) {
    for i := 0; i < b.N; i++ {
        work()
    }
}

// go fix sonrasi
func BenchmarkX(b *testing.B) {
    for b.Loop() {
        work()
    }
}
```

### Güvenli iş akışı

```bash
git checkout -b modernize-go-fix
go fix -diff ./... > fix-onizleme.diff
go test ./...                    # fix oncesi yesil mi?
go fix ./...
go test ./...                    # fix sonrasi
git diff                         # code review
```
### Üretim ipuçları

- `internal/` dışa açılmasın; public API sadece HTTP endpoint.
- Config tek yerden (`config.Load()`); magic string dağınıklığını önle.
- Makefile ile `run`, `test`, `migrate` komutlarını standartlaştır.


---

## 4. Dene

1. `legacy` paketinde `interface{}` kullanan 2–3 fonksiyon yaz.
2. `go fix -diff ./legacy/` çıktısını incele.
3. `go fix ./legacy/` uygula; `go test` ile doğrula.
4. Bilerek bozuk kod bırak; `go vet` ile yakalanıp yakalanmadığına bak.
5. Fix sonrası commit diff'ini satır satır oku.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Diff almadan fix | Beklenmedik değişiklik | Önce `-diff`, sonra uygula |
| Test olmadan fix | Regresyon fark edilmez | Fix öncesi/sonrası `go test` |
| Tüm fixer'lara kör güven | Nadir edge case | Code review zorunlu |
| Eski go fix beklentisi | Obsolete fixer'lar kaldırıldı | Go 1.26+ dokümantasyonu |
| Sadece fix, vet yok | Bazı sorunlar fixlenmez | `go vet` CI'da ayrı koşsun |

---

## 6. Mini Quiz

**S1:** Go 1.26'daki `go fix` ne ile aynı çerçeveyi paylaşır?  
**S2:** `-diff` bayrağı ne işe yarar?  
**S3:** Fix uygulamadan önce hangi komut çalıştırılmalı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `go vet` — aynı Go analysis framework.  
**C2:** Dosyaları değiştirmeden yapılacak düzeltmeleri gösterir.  
**C3:** `go test ./...` (ve tercihen `go vet ./...`) — mevcut durumun sağlam olduğunu doğrulamak için.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Küçük bir modülde en az 3 eski idiom bırak; `go fix -diff` çıktısını README'ye ekle.
- Fix öncesi/sonrası benchmark karşılaştırması yap (varsa).
- Takım için "modernize checklist" (5 madde) yaz.
- Commit mesajı: `ders 1.10.7: go fix modernizer uygulamasi`

---

## Sonraki Ders

→ [Ders 1.10.8 — //go:fix inline direktifi](10-08-go-fix-inline-direktifi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
