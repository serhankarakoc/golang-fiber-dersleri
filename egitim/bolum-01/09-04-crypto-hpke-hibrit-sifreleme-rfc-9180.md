# Ders 1.9.4 — crypto/hpke — hibrit şifreleme (RFC 9180)

🔴 **Seviye:** İleri  
**Süre:** ~50 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

**HPKE** (Hybrid Public Key Encryption), RFC 9180 standardıdır. Go 1.26'da `crypto/hpke` paketi eklendi. Alıcının public key'i ile mesaj şifrelenir; sadece private key sahibi çözer.

```
Gönderen                          Alıcı
   │  ephemeral key + KEM           │
   │  ─────────────────────────►   │  private key ile aç
   │  şifreli payload               │
```

Kullanım alanları: mesaj şifreleme, key wrapping, güvenli config dağıtımı, post-quantum hibrit modlar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

TLS transport katmanını korur; HPKE **uygulama katmanı** şifreleme sağlar:

| Senaryo | HPKE rolü |
|---------|-----------|
| E2E mesaj | Sunucu içeriği okuyamaz |
| API payload encryption | Ek katman, zero-trust |
| Anahtar dağıtımı | Public key ile wrap |
| PQC geçiş | ML-KEM + X25519 hibrit suite'ler |

Fiber API'de hassas alanları (TCKN, sağlık verisi) HPKE ile şifreleyip saklayabilirsin.

---

## 3. Nasıl Yapılır?

### Temel HPKE akışı (Go 1.26)

```go
package main

import (
    "crypto/rand"
    "fmt"

    "crypto/hpke"
)

func main() {
    // Suite: KEM + KDF + AEAD (ör. X25519 + HKDF + AES-GCM)
    suite, err := hpke.NewSuite(hpke.KEM_X25519_HKDF_SHA256,
        hpke.KDF_HKDF_SHA256, hpke.AEAD_AES_128_GCM)
    if err != nil {
        panic(err)
    }

    // Alıcı key pair
    pkR, skR, err := suite.GenerateKeyPair(rand.Reader)
    if err != nil {
        panic(err)
    }

    // Gönderen: seal (şifrele)
    sender, err := suite.NewSender(pkR, nil) // info = optional context
    if err != nil {
        panic(err)
    }
    enc, sealer, err := sender.Setup(rand.Reader)
    if err != nil {
        panic(err)
    }

    plaintext := []byte("gizli mesaj")
    ciphertext, err := sealer.Seal(plaintext, nil)
    if err != nil {
        panic(err)
    }

    // Alıcı: open (çöz)
    receiver, err := suite.NewReceiver(skR, nil)
    if err != nil {
        panic(err)
    }
    opener, err := receiver.Setup(enc)
    if err != nil {
        panic(err)
    }

    opened, err := opener.Open(ciphertext, nil)
    if err != nil {
        panic(err)
    }
    fmt.Println(string(opened))
}
```

> Suite sabitleri sürüme göre güncellenir — `go doc crypto/hpke` ile doğrula.

### Fiber — public key endpoint

```go
app.Get("/keys/public", func(c fiber.Ctx) error {
    // pkR'yi PEM veya base64 döndür — client şifrelesin
    return c.JSON(fiber.Map{"kem": "X25519", "public_key": "..."})
})

app.Post("/vault", func(c fiber.Ctx) error {
    // enc + ciphertext body'den al; HPKE open ile çöz
    return c.SendStatus(fiber.StatusCreated)
})
```

### Associated data (AAD)

```go
aad := []byte("user-id:42")
ciphertext, err := sealer.Seal(plaintext, aad)
// AAD şifrelenmez ama bütünlük korunur — değiştirilirse open başarısız
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `go doc crypto/hpke` ile suite listesini incele.
2. Yukarıdaki seal/open örneğini çalıştır.
3. Yanlış private key ile open dene — hata al.
4. AAD değiştirince open'ın başarısız olduğunu gör.
5. Post-quantum suite varsa (ML-KEM hibrit) release notes'tan dene.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Public key'i auth olmadan servis etmek | Key rotation + pinning stratejisi |
| Aynı enc key'i tekrar kullanmak | Her mesajda yeni sender setup |
| Suite uyumsuzluğu | Gönderen/alıcı aynı KEM+KDF+AEAD |
| HPKE yerine RSA PKCS#1 v1.5 | Deprecated; HPKE veya modern AEAD |
| Plaintext loglama | Şifreli payload loglama politikası |

---

## 6. Mini Quiz

**S1:** HPKE ne standardına dayanır?

**S2:** `Seal` ve `Open` ne yapar?

**S3:** AAD (associated data) nedir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** RFC 9180.

**C2:** Seal şifreler; Open private key ile çözer.

**C3:** Şifrelenmeyen ama bütünlüğü korunan ek veri (metadata); değişirse doğrulama başarısız.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** HPKE mini "vault" API.

- `GET /hpke/public-key` — alıcı public key
- `POST /hpke/store` — `{enc, ciphertext}` al, çöz, in-memory sakla
- Client script (Go veya curl+base64) ile round-trip test

**Başarı kriteri:** Seal → transmit → open döngüsünü uçtan uca çalıştırabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.5 — crypto/mlkem — ML-KEM post-quantum](09-05-crypto-mlkem-ml-kem-post-quantum.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
