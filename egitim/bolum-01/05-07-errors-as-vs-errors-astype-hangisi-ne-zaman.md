# Ders 1.5.7 — errors.As vs errors.AsType — hangisi, ne zaman?

🟡 **Seviye:** Orta→İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

Hata zincirinden **tip bilgisi çıkarmak** için iki API vardır:

| Fonksiyon | Go sürümü | Kullanım |
|-----------|-----------|----------|
| `errors.As(err, &target)` | 1.13+ | Klasik; pointer-to-pointer |
| `errors.AsType[E](err)` | 1.26+ | Generic; tip güvenli |

### errors.As — klasik

```go
var ve *ValidationError
if errors.As(err, &ve) {
    fmt.Println(ve.Field)
}
```

`As` ikinci argümana **pointer** ister çünkü eşleşen değeri oraya yazar.

### errors.AsType — Go 1.26 generic

```go
ve, ok := errors.AsType[*ValidationError](err)
if ok {
    fmt.Println(ve.Field)
}
```

Dönüş: `(T, bool)` — derleme zamanında tip güvenliği; yanlış tip geçme riski yok.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

`Is` sentinel **kimliğini** arar. `As` / `AsType` ise **tip ve alanları** çıkarır:

```go
// Is: "Bu timeout mu?"
errors.Is(err, context.DeadlineExceeded)

// AsType: "Timeout'un deadline'ı neydi?"
if te, ok := errors.AsType[*TimeoutError](err); ok {
    fmt.Println(te.Deadline)
}
```

Go 1.26'daki `AsType`, generic hata işleme kodunu sadeleştirir — özellikle birden fazla custom error tipi olan projelerde.

---

## 3. Nasıl Yapılır?

### Ortak örnek: custom hatalar

```go
package main

import (
    "errors"
    "fmt"
    "time"
)

type ValidationError struct {
    Field string
    Msg   string
}

func (e *ValidationError) Error() string {
    return fmt.Sprintf("validation [%s]: %s", e.Field, e.Msg)
}

type TimeoutError struct {
    Op       string
    Deadline time.Time
}

func (e *TimeoutError) Error() string {
    return fmt.Sprintf("timeout: %s (deadline=%v)", e.Op, e.Deadline)
}

func deep() error {
    return fmt.Errorf("katman-2: %w", &ValidationError{Field: "email", Msg: "gecersiz"})
}

func main() {
    err := fmt.Errorf("katman-1: %w", deep())

    // --- errors.As ---
    var ve *ValidationError
    if errors.As(err, &ve) {
        fmt.Println("As → alan:", ve.Field)
    }

    // --- errors.AsType (Go 1.26+) ---
    if ve2, ok := errors.AsType[*ValidationError](err); ok {
        fmt.Println("AsType → alan:", ve2.Field)
    }

    // Yanlış tip → ok=false
    if _, ok := errors.AsType[*TimeoutError](err); !ok {
        fmt.Println("TimeoutError degil")
    }
}
```

### Karar ağacı

```
Sentinel mi kontrol ediyorsun?     → errors.Is
Custom struct alanları lazım mı?   → errors.AsType (Go 1.26+) veya errors.As
Standart lib (net.Error vb.)?      → errors.As / AsType
```

### As tuzakları

```go
// Yanlış — value pointer
var ve ValidationError
errors.As(err, ve) // derleme hatasi

// Yanlış — nil pointer
var ve *ValidationError // nil
errors.As(err, &ve) // calisir ama ve hala nil olabilir (tip uyumsuz)

// Dogru
var ve *ValidationError
if errors.As(err, &ve) && ve != nil {
    // ...
}
```

### AsType avantajı

```go
// Tek satir, bool kontrolu net
if pe, ok := errors.AsType[*PathError](err); ok {
    fmt.Println(pe.Path)
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `alistirmalar/ders-1-5-7/main.go` — Go 1.26+ gerekir.
2. `ValidationError` ve `AuthError` (Code int) tanımla.
3. Wrap zinciri oluştur.
4. Her iki tip için `As` ve `AsType` ile çıkar.
5. Yanlış tip denemesi yap; `ok == false` doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `As(err, target)` value geçmek | `&target` pointer geç |
| `Is` ile struct alanı okumak | `As` / `AsType` kullan |
| Her hatayı `As` ile parse | Önce `Is` (sentinel), gerekirse `As` |
| Go 1.26 öncesi `AsType` | `errors.As` kullan veya Go güncelle |
| Interface tipi ile `As` | Interface pointer'ı geç: `var ne net.Error` |

---

## 6. Mini Quiz

**S1:** `errors.Is` ile `errors.As` arasındaki temel fark nedir?  
**S2:** `AsType[*ValidationError](err)` ne döner?  
**S3:** Wrap edilmiş hatada `As` çalışır mı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `Is` belirli bir hata değerini arar; `As` belirli bir **tip** örneğini zincirden çıkarır.  
**C2:** `(*ValidationError, bool)` — bulunursa pointer ve true.  
**C3:** Evet; zincir boyunca unwrap ederek arar.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `HTTPError{Status, Code, Message}` custom tipi yaz.
- Handler'da wrap et; en dış katmanda `AsType` ile status al, doğru HTTP kodu dön.
- Aynı kodu `errors.As` ile de yaz; ikisini karşılaştır.
- Commit: `ders 1.5.7: errors-as-vs-astype`

---

## Sonraki Ders

→ [Ders 1.5.8 — panic ve recover — ne zaman kullanılır, ne zaman kullanılmaz?](05-08-panic-ve-recover-ne-zaman-kullanilir-ne-zaman-kullanilmaz.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
