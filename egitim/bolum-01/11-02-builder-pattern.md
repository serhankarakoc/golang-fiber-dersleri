# Ders 1.11.2 — Builder pattern

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Builder pattern**, karmaşık bir nesneyi **adım adım**, zincirleme metodlarla (`Fluent API`) oluşturur. Her metod `*Builder` döndürerek çağrıları birleştirirsin.

```go
email := NewEmailBuilder().
    To("ali@example.com").
    Subject("Hos geldin").
    Body("Merhaba Ali").
    Build()
```

Go'da builder genelde **pointer receiver** ve **Build() validasyon** içerir. Functional options'a alternatif; özellikle zorunlu alan sırası ve çok adımlı kurulumda tercih edilir.

Analoji: **LEGO seti** — parçaları sırayla takarsın; `Build()` bitince model tamamlanır veya eksik parça varsa uyarır.

---

## 2. Neden Lazım?

- **Karmaşık struct**: 15 alanlı config tek constructor'da okunmaz.
- **Validasyon noktası**: `Build()` tüm alanları kontrol eder.
- **Keşfedilebilir API**: IDE autocomplete ile adım adım alan görürsün.
- **Immutable product**: Builder mutable; `Build()` sonrası dönen nesne değişmez (tercihe bağlı).

SQL sorgu builder'ları, email template builder'ları ve test fixture builder'ları Go'da yaygındır.

---

## 3. Nasıl Yapılır?

### Email builder

```go
// email/builder.go
package email

import (
    "errors"
    "strings"
)

type Email struct {
    to      string
    subject string
    body    string
    cc      []string
}

type Builder struct {
    email Email
    err   error
}

func NewBuilder() *Builder {
    return &Builder{}
}

func (b *Builder) To(addr string) *Builder {
    if b.err != nil {
        return b
    }
    b.email.to = strings.TrimSpace(addr)
    return b
}

func (b *Builder) Subject(s string) *Builder {
    if b.err != nil {
        return b
    }
    b.email.subject = s
    return b
}

func (b *Builder) Body(body string) *Builder {
    if b.err != nil {
        return b
    }
    b.email.body = body
    return b
}

func (b *Builder) CC(addrs ...string) *Builder {
    if b.err != nil {
        return b
    }
    b.email.cc = append(b.email.cc, addrs...)
    return b
}

func (b *Builder) Build() (Email, error) {
    if b.err != nil {
        return Email{}, b.err
    }
    if b.email.to == "" {
        return Email{}, errors.New("alici zorunlu")
    }
    if b.email.subject == "" {
        return Email{}, errors.New("konu zorunlu")
    }
    return b.email, nil
}
```

### Kullanım

```go
msg, err := email.NewBuilder().
    To("user@test.com").
    Subject("Dogrulama").
    Body("Kodunuz: 1234").
    CC("admin@test.com").
    Build()
if err != nil {
    log.Fatal(err)
}
```

### Hata biriktiren builder

```go
func (b *Builder) To(addr string) *Builder {
    if b.err != nil {
        return b
    }
    if !strings.Contains(addr, "@") {
        b.err = errors.New("gecersiz email")
        return b
    }
    b.email.to = addr
    return b
}
```

İlk hata sonrası zincir devam eder ama `Build()` hatayı döner.

### Builder vs functional options

| | Builder | Functional options |
|---|---------|-------------------|
| Stil | Zincirleme metod | `New(WithX(), WithY())` |
| Validasyon | Build()'de toplu | New()'de veya option'da |
| Go idiom | Java'dan gelme, ama kullanışlı | Daha "Go-native" |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `email` builder paketini oluştur.
2. Zorunlu alan validasyonu ekle; eksik `To` ile `Build()` hata versin.
3. `CC` ile çoklu alıcı desteği ekle.
4. Hatalı email ile zincirin `Build()`'de fail ettiğini test et.
5. Aynı yapıyı functional options ile yeniden yaz; hangisini tercih ettiğini not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Build() pointer döndürmek | Dışarıdan mutation | Değer veya read-only struct |
| Builder'ı tekrar kullanmak | Eski state kalır | Build sonrası yeni builder |
| Validasyon eksik | Geçersiz product | Build()'de zorunlu kontrol |
| Her metodda panic | Test zor | error biriktir veya Build error |
| Thread-safe olmayan builder | Race | Builder goroutine başına |

---

## 6. Mini Quiz

**S1:** Builder metodları genelde ne döndürür?  
**S2:** Validasyon nerede yapılmalı?  
**S3:** Go'da builder'ın dezavantajı nedir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `*Builder` — zincirleme için.  
**C2:** `Build()` — tüm alanlar toplandıktan sonra.  
**C3:** Java tarzı verbose olabilir; küçük struct'larda gereksiz.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `HTTPRequestBuilder` yaz: method, path, header, body; `Build() (*http.Request, error)`.
- Tablo güdümlü test ile en az 4 Build senaryosu.
- Builder + immutable product (`Build()` kopya dönsün) uygula.
- Commit mesajı: `ders 1.11.2: email builder pattern`

---

## Sonraki Ders

→ [Ders 1.11.3 — Repository pattern](11-03-repository-pattern.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
