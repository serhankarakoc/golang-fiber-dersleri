# Ders 1.5.5 — Özel hata tipleri ve struct

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

Sentinel hatalar sadece "hangi hata?" sorusunu cevaplar. **Özel hata tipi (custom error type)** ise "neden, hangi alan, hangi kod?" gibi **yapılandırılmış bilgi** taşır:

```go
type ValidationError struct {
    Field   string
    Message string
}

func (e *ValidationError) Error() string {
    return fmt.Sprintf("validation: alan=%q mesaj=%q", e.Field, e.Message)
}
```

`Error() string` metodu tanımlandığında struct otomatik olarak `error` arayüzünü implement eder. Çağıran taraf tip bilgisine erişebilir:

```go
var ve *ValidationError
if errors.As(err, &ve) {
    fmt.Println("Hatalı alan:", ve.Field)
}
```

Analoji: Sentinel bir **trafik işareti**dir ("dur"). Custom type ise **kaza raporu**dur — plaka, hız, yol koşulları dahil.

---

## 2. Neden Lazım?

API ve log sistemlerinde bağlam kritiktir:

| Sentinel | Custom type |
|----------|-------------|
| `ErrInvalidInput` | `ValidationError{Field: "email", Message: "gecersiz format"}` |
| Karşılaştırma kolay | Zengin metadata |
| Tek durum | Birden fazla alan hatası listelenebilir |

HTTP 400 yanıtında JSON body üretmek, retry kararı vermek veya metrik etiketlemek için struct tabanlı hatalar idealdir.

---

## 3. Nasıl Yapılır?

### Tek alan hatası

```go
package main

import (
    "errors"
    "fmt"
)

type NotFoundError struct {
    Resource string
    ID       int
}

func (e *NotFoundError) Error() string {
    return fmt.Sprintf("%s bulunamadi (id=%d)", e.Resource, e.ID)
}

func FindProduct(id int) error {
    return &NotFoundError{Resource: "urun", ID: id}
}

func main() {
    err := FindProduct(42)
    fmt.Println(err)

    var nfe *NotFoundError
    if errors.As(err, &nfe) {
        fmt.Printf("Kaynak: %s, ID: %d\n", nfe.Resource, nfe.ID)
    }
}
```

### Birden fazla validasyon hatası

```go
type FieldError struct {
    Field   string
    Message string
}

type MultiValidationError struct {
    Errors []FieldError
}

func (e *MultiValidationError) Error() string {
    return fmt.Sprintf("%d alan hatasi", len(e.Errors))
}

func (e *MultiValidationError) Add(field, msg string) {
    e.Errors = append(e.Errors, FieldError{Field: field, Message: msg})
}

func ValidateUser(name, email string) error {
    mve := &MultiValidationError{}
    if name == "" {
        mve.Add("name", "bos olamaz")
    }
    if !strings.Contains(email, "@") {
        mve.Add("email", "gecersiz format")
    }
    if len(mve.Errors) > 0 {
        return mve
    }
    return nil
}
```

### HTTP status taşıyan hata

```go
type HTTPError struct {
    Status  int
    Code    string
    Message string
}

func (e *HTTPError) Error() string {
    return fmt.Sprintf("http %d: %s - %s", e.Status, e.Code, e.Message)
}
```

### Pointer vs value receiver

Custom error'larda genelde **pointer receiver** kullan — `errors.As` pointer bekler:

```go
var he *HTTPError
errors.As(err, &he) // he *HTTPError tipinde
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `alistirmalar/ders-1-5-5/main.go` oluştur.
2. `RegisterRequest` struct'ı: `Username`, `Password`, `Age`.
3. `ValidateRegister` fonksiyonu:
   - Username boş → hata
   - Password < 8 karakter → hata
   - Age < 18 → hata
4. `MultiValidationError` döndür; `errors.As` ile alan listesini yazdır.
5. Tek hata varsa bile aynı tipi kullan — tutarlılık.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `Error()` metodunu unutmak | `error` arayüzü implement edilmez |
| Value receiver ile `As` | Pointer döndür veya pointer receiver kullan |
| Her şeyi custom type yapmak | Sentinel yeterliyse onu kullan |
| `Error()` içinde hassas veri | Şifre/token loglanmasın |
| Unexported alanlar + dış erişim | Export et veya accessor metot yaz |

---

## 6. Mini Quiz

**S1:** Bir struct'ın `error` olması için hangi metot gerekir?  
**S2:** `MultiValidationError` sentinel'e göre ne avantaj sağlar?  
**S3:** `errors.As(err, &ve)` ifadesinde `ve` neden pointer?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `Error() string`  
**C2:** Birden fazla alan hatasını tek seferde taşıyabilir; metadata zengindir.  
**C3:** `As` eşleşen değeri bu pointer'a yazar; nil pointer geçilir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `PaymentError` struct'ı: `OrderID`, `Reason`, `Retryable bool`.
- Retryable=true ise log'a "tekrar dene" yaz; false ise "kalici hata".
- Fiber/HTTP handler'da JSON error response üret (struct → JSON map).
- Commit: `ders 1.5.5: ozel-hata-tipleri`

---

## Sonraki Ders

→ [Ders 1.5.6 — errors.Is — hata zincirinde arama](05-06-errors-is-hata-zincirinde-arama.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
