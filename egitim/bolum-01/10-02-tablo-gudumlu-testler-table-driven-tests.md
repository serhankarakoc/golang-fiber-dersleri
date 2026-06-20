# Ders 1.10.2 — Tablo güdümlü testler (table-driven tests)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**Tablo güdümlü test (table-driven test)**, birden fazla girdi/çıktı senaryosunu tek bir test fonksiyonunda **slice of struct** ile tanımlama kalıbıdır. Go topluluğunun en yaygın test stilidir.

```go
tests := []struct {
    name string
    a, b int
    want int
}{
    {"pozitif", 2, 3, 5},
    {"sifir", 0, 0, 0},
    {"negatif", -1, 1, 0},
}
for _, tt := range tests {
    t.Run(tt.name, func(t *testing.T) {
        if got := Topla(tt.a, tt.b); got != tt.want {
            t.Errorf("Topla(%d,%d) = %d; want %d", tt.a, tt.b, got, tt.want)
        }
    })
}
```

Her satır bir **test case**; `name` alanı hata mesajlarında hangi senaryonun kırıldığını hemen gösterir.

Analoji: Tek tek sınav kağıdı yazmak yerine **cevap anahtarlı soru bankası** hazırlamak — aynı fonksiyonu farklı satırlarla tekrar tekrar sınarsın.

---

## 2. Neden Lazım?

- **Tekrar azalır**: Aynı `if got != want` bloğunu kopyalamazsın.
- **Yeni senaryo eklemek kolay**: Struct slice'a bir satır eklersin.
- **Okunabilirlik**: Fonksiyonun hangi edge case'leri kapsadığı bir bakışta görülür.
- **Subtest entegrasyonu**: `t.Run(tt.name, ...)` ile her satır ayrı raporlanır (Ders 1.10.3).

Backend'de validasyon fonksiyonları (email, şifre gücü, pagination limiti) onlarca kombinasyon gerektirir; tablo güdümlü yapı bunu yönetilebilir kılar.

---

## 3. Nasıl Yapılır?

### Doğrulama fonksiyonu

```go
// validate/email.go
package validate

import (
    "errors"
    "strings"
)

var ErrBosEmail = errors.New("email bos olamaz")

func EmailGecerliMi(email string) error {
    email = strings.TrimSpace(email)
    if email == "" {
        return ErrBosEmail
    }
    if !strings.Contains(email, "@") || !strings.Contains(email, ".") {
        return errors.New("gecersiz email formati")
    }
    return nil
}
```

### Tablo güdümlü test

```go
// validate/email_test.go
package validate

import (
    "errors"
    "testing"
)

func TestEmailGecerliMi(t *testing.T) {
    tests := []struct {
        name    string
        email   string
        wantErr error
    }{
        {"gecerli", "ali@example.com", nil},
        {"bos", "", ErrBosEmail},
        {"bosluk", "   ", ErrBosEmail},
        {"atsiz", "ali.example.com", errors.New("gecersiz email formati")},
        {"noktasiz", "ali@localhost", errors.New("gecersiz email formati")},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            err := EmailGecerliMi(tt.email)
            if tt.wantErr == nil {
                if err != nil {
                    t.Fatalf("beklenmeyen hata: %v", err)
                }
                return
            }
            if err == nil {
                t.Fatal("hata bekleniyordu, nil geldi")
            }
            if !errors.Is(err, tt.wantErr) && err.Error() != tt.wantErr.Error() {
                t.Errorf("got %q, want %q", err, tt.wantErr)
            }
        })
    }
}
```

### Hata bekleyen testlerde `wantErr` kalıbı

Sentinel hatalar için `errors.Is`, özel mesajlar için string karşılaştırma veya `errors.As` kullan. Karışık senaryolarda `wantErr error` yerine `wantErr bool` + ayrı kontrol de tercih edilir.

### Benchmark ile tablo (opsiyonel)

Ağır fonksiyonlarda her case için ayrı sub-benchmark:

```go
func BenchmarkEmailGecerliMi(b *testing.B) {
    emails := []string{"a@b.co", "invalid", ""}
    for _, email := range emails {
        b.Run(email, func(b *testing.B) {
            for b.Loop() {
                EmailGecerliMi(email)
            }
        })
    }
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `alistirmalar/ders-1-10-2/` altında `validate` paketini oluştur.
2. `PalindromMu(s string) bool` fonksiyonu yaz (Türkçe karakter olmadan basit tut).
3. En az 6 satırlık tablo güdümlü test yaz: `"aba"`, `"ab"`, `""`, `"a"`, `"AbBa"`, `" radar "`.
4. Bilerek bir satırda yanlış `want` ver; hangi `t.Run` adının FAIL verdiğini `-v` ile gör.
5. Düzelt ve tüm testlerin geçtiğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| `for _, tt := range tests` içinde `tt` yakalama hatası | Go 1.21 öncesi loop değişkeni paylaşılırdı | Go 1.22+ otomatik; eski sürümde `tt := tt` |
| Anlamsız `name` alanı | CI log'unda senaryo ayırt edilemez | `"bos_email"`, `"gecersiz_format"` gibi açıklayıcı ad |
| Tablo dışında tek test + tablo karışımı | Bakım zorlaşır | Mümkünse tüm case'ler tabloda |
| Pointer/slice alanlarında paylaşılan referans | Testler birbirini etkiler | Her satırda yeni değer veya kopya |
| `t.Errorf` içinde sadece `got != want` | Debug zor | Girdileri de yazdır: `Topla(%d,%d)` |

---

## 6. Mini Quiz

**S1:** Tablo güdümlü testin temel veri yapısı nedir?  
**S2:** `name` alanı neden önerilir?  
**S3:** Yeni bir edge case eklemek için ne yaparsın?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `[]struct{ ... }` — struct slice.  
**C2:** Subtest adı ve hata raporunda senaryoyu ayırt etmek için.  
**C3:** Slice'a yeni bir struct satırı eklemek yeterli; ayrı test fonksiyonu gerekmez.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `ParseSayfa(page string) (int, error)` için tablo güdümlü test yaz: geçerli sayfa, 0, negatif, boş string, harf içeren.
- Hata mesajlarını `errors.Is` ile doğrula.
- README'ye test tablosunun kaç senaryo kapsadığını not et.
- Commit mesajı: `ders 1.10.2: tablo gudumlu email ve sayfa testleri`

---

## Sonraki Ders

→ [Ders 1.10.3 — t.Run, subtest, parallel test](10-03-t-run-subtest-parallel-test.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
