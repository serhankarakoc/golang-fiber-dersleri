# Ders 6.11 — Fuzzing (`go test -fuzz`)

🟡 **Seviye:** İleri  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 6.3

---

## 1. Bu Nedir?

**Fuzzing**, rastgele (ve zamanla akıllılaşan) girdilerle fonksiyonunuzu bombardıman ederek crash, panic veya invariant ihlali arayan otomatik test türüdür.

Go 1.18+ yerleşik fuzz desteği sunar:

```powershell
go test -fuzz=FuzzValidateEmail -fuzztime=30s
```

Fuzzer başarısız girdi bulursa **`testdata/fuzz/FuzzValidateEmail/`** altına kaydeder; regression testi olarak kalır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Manuel testler bilinen senaryoları kapsar. Fuzzing **düşünmediğiniz girdileri** bulur:

- Null byte içeren email
- 10 MB'lık JSON string
- Unicode normalization saldırıları
- Integer overflow edge case

Özellikle **parser, validator, serializer** fonksiyonları fuzzing adayıdır.

---

## 3. Nasıl Yapılır?

### Temel fuzz testi

```go
// internal/validator/email_fuzz_test.go
package validator_test

import (
    "testing"
    "unicode/utf8"
)

func FuzzValidateEmail(f *testing.F) {
    // Seed corpus — başlangıç girdileri
    f.Add("user@example.com")
    f.Add("")
    f.Add("not-an-email")
    f.Add("@missing-local.com")

    f.Fuzz(func(t *testing.T, email string) {
        // Invariant: panic olmamalı
        result := validator.ValidateEmail(email)

        // Invariant: geçerli email UTF-8 olmalı
        if result && !utf8.ValidString(email) {
            t.Fatalf("geçerli sayılan ama invalid UTF-8: %q", email)
        }

        // Invariant: boş string geçerli olmamalı
        if email == "" && result {
            t.Fatal("boş email geçerli olamaz")
        }
    })
}
```

### JSON parser fuzz

```go
func FuzzParseCreateUserInput(f *testing.F) {
    f.Add([]byte(`{"email":"a@b.com","name":"Ali"}`))
    f.Add([]byte(`{}`))
    f.Add([]byte(`{"email":123}`))

    f.Fuzz(func(t *testing.T, data []byte) {
        var input domain.CreateUserInput
        err := json.Unmarshal(data, &input)
        if err != nil {
            return // parse hatası OK
        }
        // Parse başarılıysa validation panic etmemeli
        _ = validator.ValidateCreateUserInput(input)
    })
}
```

### Fiber handler fuzz (dikkatli)

```go
func FuzzSearchHandler(f *testing.F) {
    app := setupSearchApp()
    f.Add("go")
    f.Add("")
    f.Add(strings.Repeat("a", 10000))

    f.Fuzz(func(t *testing.T, query string) {
        url := "/search?q=" + url.QueryEscape(query)
        resp, err := app.Test(httptest.NewRequest("GET", url, nil), fiber.TestConfig{
            Timeout: 2 * time.Second,
        })
        if err != nil {
            t.Fatal(err)
        }
        resp.Body.Close()
        // Invariant: 500 dönmemeli (validation hatası 400 OK)
        if resp.StatusCode == 500 {
            t.Fatalf("internal error query=%q", query)
        }
    })
}
```

### Çalıştırma

```powershell
# Belirli süre fuzz
go test ./internal/validator/... -fuzz=FuzzValidateEmail -fuzztime=1m

# Corpus'tan regression (normal test)
go test ./internal/validator/... -run=FuzzValidateEmail
```

### CI'da fuzz (kısa)

```yaml
- name: Fuzz (smoke)
  run: go test ./internal/validator/... -fuzz=. -fuzztime=10s
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Bir validator fonksiyonunuz için fuzz test yazın.
2. 1 dakika fuzz çalıştırın; crash bulursa düzeltin ve corpus'a kaydedin.
3. En az 3 seed corpus girdisi ekleyin.
4. Notları `notlarim/6.11.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| DB/network fuzz içinde | Pure fonksiyonları fuzz'la |
| Invariant tanımsız fuzz | Net kurallar: panic yok, 500 yok |
| Sonsuz fuzz CI'da | `-fuzztime=10s` ile sınırla |
| Global state fuzz | Her iteration temiz state |
| Fuzz fonksiyonunda `t.Parallel()` | Desteklenmez; kaldır |

---

## 6. Mini Quiz

**S1:** Fuzz test normal testten farkı nedir?  
**S2:** Seed corpus ne işe yarar?  
**S3:** Fuzz failure kaydedilir mi?  
**S4:** Hangi fonksiyonlar fuzz adayıdır?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Girdiler otomatik üretilir/evrimleşir; manuel senaryo yazmaya gerek kalmaz.  
**C2:** Fuzzer'a başlangıç noktası verir; anlamlı girdilerle hızlı başlar.  
**C3:** Evet; `testdata/fuzz/` altına regression corpus olarak kaydedilir.  
**C4:** Parser, validator, serializer, pure business logic.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `SanitizeFilename` fonksiyonu yaz ve fuzz'la: path traversal (`../`), null byte, 255+ karakter. Invariant: çıktı her zaman güvenli dosya adı.

---

## Sonraki Ders

→ [Ders 6.12 — Benchmark test — handler performansı](06-12-benchmark-test-handler-performansi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
