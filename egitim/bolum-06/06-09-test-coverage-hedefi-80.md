# Ders 6.9 — Test Coverage Hedefi (%80+)

🟡 **Seviye:** Orta  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.3–6.8

---

## 1. Bu Nedir?

**Test coverage (kapsam)**, kodunuzun yüzde kaçının testler tarafından çalıştırıldığını ölçer.

Go üç coverage modu sunar:

| Mod | Komut | Anlam |
|-----|-------|-------|
| Set | `go test -cover` | Paket bazlı yüzde |
| Profile | `go test -coverprofile=c.out` | Satır bazlı profil |
| HTML | `go tool cover -html=c.out` | Görsel rapor |

```
Coverage %80 = Kod satırlarının %80'i en az bir testte çalıştırıldı
```

**Önemli:** Yüksek coverage kaliteli test garantisi değildir; ama test edilmemiş kodu görünür kılar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- PR'da "bu paket hiç test edilmemiş" uyarısı
- Regresyon riski yüksek dosyaları önceliklendirme
- CI gate: `%80 altı → merge engeli`

Fiber API projelerinde tipik hedef:

| Katman | Hedef |
|--------|-------|
| `internal/service` | %85+ |
| `internal/handler` | %80+ |
| `internal/repository` | %75+ (integration ile) |
| `cmd/` | Smoke test yeterli |

---

## 3. Nasıl Yapılır?

### Temel coverage

```powershell
go test ./internal/... -cover
```

Örnek çıktı:

```
ok   myapp/internal/service   0.042s  coverage: 87.3% of statements
ok   myapp/internal/handler   0.031s  coverage: 72.1% of statements
```

### Profil oluşturma

```powershell
go test ./internal/... -coverprofile=coverage.out -covermode=atomic
go tool cover -func=coverage.out
```

`-covermode=atomic` race detector ile uyumludur.

### HTML rapor

```powershell
go tool cover -html=coverage.out -o coverage.html
start coverage.html   # Windows
```

Kırmızı satırlar = hiç test edilmemiş.

### Paket bazlı minimum gate

```powershell
# scripts/check-coverage.ps1
$threshold = 80.0
$output = go test ./internal/service/... -coverprofile=svc.out 2>&1
$line = $output | Select-String "coverage:"
if ($line -match "(\d+\.\d+)%") {
    $pct = [double]$Matches[1]
    if ($pct -lt $threshold) {
        Write-Error "Service coverage $pct% < $threshold%"
        exit 1
    }
}
```

### Makefile

```makefile
.PHONY: cover cover-html

cover:
	go test ./internal/... -coverprofile=coverage.out -covermode=atomic
	go tool cover -func=coverage.out | tail -1

cover-html: cover
	go tool cover -html=coverage.out -o coverage.html
```

### Test edilmemiş kodu bulma

```powershell
go tool cover -func=coverage.out | Sort-Object { [double]($_ -split '\t')[-1].TrimEnd('%') } | Select-Object -First 10
```

En düşük coverage'lı fonksiyonlara odaklanın.

### Anlamlı coverage artırma

**Düşük değer:** Sadece satır çalıştırmak için boş assert.  
**Yüksek değer:** Error path, edge case, domain kuralı testleri.

```go
// Bu test coverage artırır AMA kalite katmaz:
func TestUserService_Placeholder(t *testing.T) {
    svc := service.NewUserService(nil)
    _ = svc // sadece instantiate
}

// Bu test hem coverage hem kalite:
func TestUserService_Register_InvalidEmail(t *testing.T) {
    svc := service.NewUserService(newFakeUserRepo())
    _, err := svc.Register(ctx, domain.RegisterInput{Email: "invalid"})
    if !errors.Is(err, domain.ErrInvalidEmail) {
        t.Fatal(err)
    }
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Projenizde `go test -coverprofile` çalıştırın.
2. HTML raporda en az 5 kırmızı satır bulun; her biri için test yazın.
3. Toplam coverage'ı %80'e çıkarın.
4. Sonuçları `notlarim/6.9.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| %100 coverage takıntısı | Diminishing returns; kritik path'e odaklan |
| Generated code coverage'a dahil | `.gitignore` veya `-coverpkg` filtrele |
| Sadece happy path → yüksek % | Error branch'leri özellikle test et |
| Integration hariç repo coverage düşük | `-tags=integration` ayrı job |
| Coverage dosyasını commit etmek | `.gitignore`'a `coverage.out` ekle |

---

## 6. Mini Quiz

**S1:** `-coverprofile` ne üretir?  
**S2:** `-covermode=atomic` ne zaman gerekli?  
**S3:** %80 coverage iyi test garantisi midir?  
**S4:** Hangi katman en yüksek coverage hedeflemeli?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Satır bazlı coverage profil dosyası (`.out`).  
**C2:** `-race` bayrağı ile birlikte coverage ölçerken.  
**C3:** Hayır; assertion kalitesi ayrı konu; ama test edilmemiş kodu gösterir.  
**C4:** `internal/service` — iş kuralları en kritik katman.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** CI'da coverage gate ekle: toplam %80 altında fail. `coverage.html`'i artifact olarak yükle (Ders 6.15 ile entegre). README'ye badge ekle.

---

## Sonraki Ders

→ [Ders 6.10 — Mock desenleri — interface mock](06-10-mock-desenleri-interface-mock.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
