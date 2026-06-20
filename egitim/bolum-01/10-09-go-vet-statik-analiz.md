# Ders 1.10.9 — go vet — statik analiz

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**`go vet`**, Go kaynak kodunu derlemeden (kısmen typecheck ile) tarayan **statik analiz** aracıdır. Muhtemel bug'ları, şüpheli kalıpları ve API yanlış kullanımlarını raporlar.

```bash
go vet ./...
go vet -vettool=custom ./...   # ozel analyzer
```

Yaygın kontroller:

- `Printf` format string uyumsuzluğu
- `unreachable` kod
- `copy` lock value (mutex kopyalama)
- Yanlış `struct` tag
- Test fonksiyon imzası hataları (`testing.T` eksik)
- HTTP response body kapatılmaması

Go 1.26'da `go vet` ile **`go fix`** aynı analiz çerçevesini paylaşır — vet uyarı verir, fix otomatik düzeltebilir.

Analoji: Kodunun **spell-check**'i — yazım hatası derleme geçse bile anlam bozulabilir; vet erken yakalar.

---

## 2. Neden Lazım?

Derleyici birçok mantık hatasını yakalamaz:

```go
fmt.Printf("%d", "metin")  // derlenir, runtime'da patlar
```

`go vet` bunu build öncesi bildirir. CI'da `go vet ./...` standart adımdır; PR merge öncesi zorunlu tutulur.

Fiber projelerinde handler imzası, context leak, mutex copy gibi sorunlar vet ve custom linter'larla birlikte ele alınır.

---

## 3. Nasıl Yapılır?

### Vet'in yakalayacağı örnekler

```go
// bad/vet_ornekleri.go
package bad

import (
    "fmt"
    "sync"
)

func PrintfHatasi() {
    fmt.Printf("%d", "string") // vet: wrong type
}

func Unreachable() {
    return
    fmt.Println("ulasilamaz") // vet: unreachable code
}

func LockCopy() {
    var mu sync.Mutex
    mu2 := mu // vet: copylocks
    _ = mu2
}
```

```bash
go vet ./bad/
```

### Test imzası hatası

```go
// vet bunu raporlar: first argument should be *testing.T
func TestYanlis(h *testing.H) {}
```

Doğrusu:

```go
func TestDogru(t *testing.T) {}
```

### CI entegrasyonu

```yaml
# .github/workflows/ci.yml (ornek)
- name: Vet
  run: go vet ./...
```

### vet vs test

| | `go test` | `go vet` |
|---|-----------|----------|
| Çalıştırır mı | Evet | Hayır (analiz) |
| Davranış doğrular | Evet | Potansiyel bug |
| Hız | Yavaş (I/O) | Görece hızlı |

Her ikisi de CI'da koşulmalı.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `bad` paketinde yukarıdaki üç vet örneğini yaz.
2. `go vet ./bad/` çıktısını kaydet; her uyarıyı anla.
3. Hataları düzelt; vet temiz geçene kadar tekrarla.
4. Yanlış test imzası ekle; vet mesajını oku.
5. `go vet` + `go test` + `go build` üçlüsünü sırayla çalıştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Vet'i CI'da atlamak | Format bug prod'a gider | Her PR'da `go vet ./...` |
| Uyarıyı görmezden gelmek | Teknik borç | Düzelt veya nadir ise `#nosec` benzeri gerekçe |
| Sadece IDE'ye güvenmek | IDE her analyzer'ı koşmaz | CLI vet resmi |
| Vet = linter sanmak | vet sınırlı | staticcheck/golangci-lint ekle |
| Vendor'da vet | Gürültü | `./...` kendi koduna odaklan |

---

## 6. Mini Quiz

**S1:** `go vet` kodu çalıştırır mı?  
**S2:** Printf format uyumsuzluğu neden tehlikelidir?  
**S3:** Go 1.26'da vet ile fix arasındaki ilişki nedir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; statik analiz yapar, test execute etmez.  
**C2:** Derleme geçer ama runtime panic veya yanlış çıktı üretir.  
**C3:** Aynı analysis framework; vet diagnostic, fix otomatik düzeltme sunar.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Projene bilerek 3 vet uyarısı ekle; düzeltme PR'ı simüle et (branch + diff).
- Makefile veya script'e `lint: go vet ./...` hedefi ekle.
- Vet'in yakalamadığı bir mantık hatası yaz; test ile yakala — farkı not al.
- Commit mesajı: `ders 1.10.9: go vet ornekleri ve duzeltme`

---

## Sonraki Ders

→ [Ders 1.10.10 — staticcheck, golangci-lint](10-10-staticcheck-golangci-lint.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
