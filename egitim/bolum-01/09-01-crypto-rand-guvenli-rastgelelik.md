# Ders 1.9.1 — crypto/rand — güvenli rastgelelik

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

`crypto/rand`, kriptografik olarak güvenli rastgele sayı üreten pakettir. OS'in entropy kaynağını kullanır (Windows: BCrypt, Linux: getrandom).

```go
import "crypto/rand"

b := make([]byte, 32)
_, err := rand.Read(b) // API anahtarı, salt, session ID için
```

`math/rand` ile karıştırma — o **tahmin edilebilir**, güvenlik için **uygun değil**.

```
math/rand   →  Benchmark, simülasyon, oyun
crypto/rand →  Token, salt, IV, key generation
```

---

## 2. Neden Lazım?

Fiber API'de güvenli rastgelelik şu alanlarda zorunlu:

| Kullanım | Neden crypto/rand |
|----------|-------------------|
| JWT/session token | Tahmin edilemez olmalı |
| CSRF token | Saldırgan üretememeli |
| Parola salt | Rainbow table kırılsın diye |
| API key | Brute-force zorlaşsın |

`math/rand` seed bilinirse tüm "rastgele" değerler tahmin edilir — production felaketi.

---

## 3. Nasıl Yapılır?

### Temel byte okuma

```go
package main

import (
    "crypto/rand"
    "encoding/hex"
    "fmt"
)

func main() {
    key := make([]byte, 32) // 256 bit
    if _, err := rand.Read(key); err != nil {
        panic(err)
    }
    fmt.Println("API key:", hex.EncodeToString(key))
}
```

### Güvenli token üretimi

```go
func generateToken(n int) (string, error) {
    b := make([]byte, n)
    if _, err := rand.Read(b); err != nil {
        return "", err
    }
    return hex.EncodeToString(b), nil
}

// 32 byte = 64 hex karakter
token, err := generateToken(32)
```

### Fiber middleware — request ID

```go
func requestID() fiber.Handler {
    return func(c fiber.Ctx) error {
        id, err := generateToken(16)
        if err != nil {
            return fiber.ErrInternalServerError
        }
        c.Set("X-Request-ID", id)
        c.Locals("requestID", id)
        return c.Next()
    }
}
```

### `rand.Int` ve aralık (Go 1.22+)

```go
import "crypto/rand"

// 0 <= n < 100 arası güvenli rastgele
n, err := rand.Int(rand.Reader, big.NewInt(100))
```

Modulo bias'tan kaçınmak için büyük aralıklarda `rand.Int` tercih et.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. 32 byte `rand.Read` ile token üret; hex yazdır.
2. Aynı kodu 5 kez çalıştır — çıktılar farklı mı?
3. `math/rand` ile aynı boyutta değer üret; farkı yorumla.
4. Fiber endpoint'inde login sonrası session token döndür.
5. Token uzunluğu 256 bit (32 byte) mi kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `math/rand` ile session token | `crypto/rand` kullan |
| Kısa token (4–8 byte) | En az 128 bit (16 byte); tercihen 256 bit |
| `rand.Read` hatasını yutmak | Her zaman `err` kontrol et |
| `% len` ile modulo bias | `rand.Int` ile uniform dağılım |
| UUID v4 sanıp crypto güven | UUID kütüphanesinin rand kaynağını doğrula |

---

## 6. Mini Quiz

**S1:** `crypto/rand` ile `math/rand` arasındaki fark nedir?

**S2:** Session token için önerilen minimum entropy?

**S3:** `rand.Read` hata döndürürse ne yapmalısın?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** crypto/rand kriptografik güvenlik; math/rand tahmin edilebilir (seed'e bağlı).

**C2:** En az 128 bit (16 byte); production'da genelde 256 bit (32 byte).

**C3:** İşlemi durdur; token/anahtar üretme — entropy tükenmesi veya OS hatası olabilir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber `/auth/register` endpoint'i.

- Kullanıcı oluştur; e-posta doğrulama token'ı üret (`crypto/rand`, 32 byte, hex)
- Token'ı response'da döndürme — sadece log/simülasyon
- `math/rand` kullanan yanlış versiyonu yaz; güvenlik açığını 5 maddeyle açıkla

**Başarı kriteri:** Neden crypto/rand şart olduğunu somut saldırı senaryosuyla anlatabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.2 — crypto/bcrypt / golang.org/x/crypto/argon2 — parola hash](09-02-crypto-bcrypt-golang-org-x-crypto-argon2-parola-hash.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
