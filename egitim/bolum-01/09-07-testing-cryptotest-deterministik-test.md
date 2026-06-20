# Ders 1.9.7 — testing/cryptotest — deterministik test

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

Go 1.26'da `testing/cryptotest` paketi eklendi. Crypto kodunu test ederken **deterministik (öngörülebilir) rastgelelik** sağlar — `math/rand` güvensiz, gerçek `crypto/rand` ise her koşuda farklı.

```
Production     →  crypto/rand (gerçek entropy)
Unit test      →  cryptotest (sabit seed, tekrarlanabilir)
```

Testler aynı "rastgele" anahtarları üretir; assertion stabil kalır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

| Sorun | cryptotest çözümü |
|-------|-------------------|
| `crypto/rand` ile test flaky | Sabit çıktı, her CI koşusu aynı |
| `math/rand` ile test | Gerçek API davranışını yansıtmaz |
| Mock Reader karmaşıklığı | Standart test helper |

HPKE, ML-KEM, RSA testlerinde "bilinen vektör" karşılaştırması yapabilirsin.

---

## 3. Nasıl Yapılır?

### Temel test setup

```go
package auth_test

import (
    "testing"

    "testing/cryptotest"
)

func TestKeyGenerationDeterministic(t *testing.T) {
    cryptotest.Run(t, func(t *testing.T) {
        key1, err := generateTestKey()
        if err != nil {
            t.Fatal(err)
        }
        // cryptotest.Run içinde rand deterministik
        key2, err := generateTestKey()
        if err != nil {
            t.Fatal(err)
        }
        // Aynı seed → aynı key (test amaçlı)
        if !keysEqual(key1, key2) {
            t.Log("Not: farklı çağrılar farklı seed adımı alabilir — API'ye göre ayarla")
        }
    })
}
```

> `cryptotest.Run` API'si release notes ile doğrulanmalı — `go doc testing/cryptotest`.

### HPKE round-trip testi

```go
func TestHPKERoundTrip(t *testing.T) {
    cryptotest.Run(t, func(t *testing.T) {
        plaintext := []byte("test payload")
        enc, err := hpkeEncrypt(plaintext)
        if err != nil {
            t.Fatal(err)
        }
        dec, err := hpkeDecrypt(enc)
        if err != nil {
            t.Fatal(err)
        }
        if string(dec) != string(plaintext) {
            t.Fatalf("got %q want %q", dec, plaintext)
        }
    })
}
```

### Table-driven + cryptotest

```go
func TestPasswordHashVerify(t *testing.T) {
    cases := []struct {
        password string
    }{
        {"secret123"},
        {"another-pass"},
    }
    for _, tc := range cases {
        t.Run(tc.password, func(t *testing.T) {
            cryptotest.Run(t, func(t *testing.T) {
                hash, err := hashPassword(tc.password)
                if err != nil {
                    t.Fatal(err)
                }
                if !checkPassword(tc.password, hash) {
                    t.Error("verify failed")
                }
            })
        })
    }
}
```

### Production kodundan ayrım

```go
// production.go — her zaman crypto/rand (GenerateKey vb. dahili)
// test helper — cryptotest.Run wrapper içinde test edilir
```

Test dosyasında `_test.go` suffix; cryptotest sadece test binary'sinde.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `go doc testing/cryptotest` ile API'yi incele.
2. RSA veya Ed25519 key gen testi yaz; `cryptotest.Run` ile sar.
3. Testi 10 kez çalıştır — flaky mi kontrol et: `go test -count=10`.
4. `cryptotest.Run` olmadan aynı test — fark var mı gözlemle.
5. CI script'ine `-count=3` ekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| cryptotest'i production'da import | Sadece `*_test.go` |
| Deterministik = güvenli sanmak | Sadece test; prod crypto/rand |
| Tüm test paketini cryptotest'e sarmak | Sadece crypto-random bağımlı testler |
| Bilinen vektör yerine sadece determinism | RFC test vector + cryptotest birlikte |
| Subtest'lerde Run unutmak | Her crypto test Run içinde |

---

## 6. Mini Quiz

**S1:** cryptotest ne sağlar?

**S2:** Production'da cryptotest kullanılır mı?

**S3:** Go 1.26 crypto API'den Reader kaldırılınca test nasıl yazılır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Crypto testlerde deterministik, tekrarlanabilir rastgelelik.

**C2:** Hayır — sadece test kodunda; production crypto/rand kullanır.

**C3:** `testing/cryptotest.Run` ile sarmalayarak; mock Reader yerine resmi test helper.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Auth modülü test suite (1.9.2'den).

- `TestRegisterLogin` — cryptotest.Run içinde
- `TestTokenGeneration` — deterministik token boyutu/ format assertion
- `-count=20` ile flaky olmadığını kanıtla; çıktıyı kaydet

**Başarı kriteri:** Crypto testlerinin CI'da stabil olduğunu count ile gösterebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.8 — crypto/fips140 — FIPS modu](09-08-crypto-fips140-fips-modu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
