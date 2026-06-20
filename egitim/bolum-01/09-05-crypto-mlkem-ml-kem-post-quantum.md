# Ders 1.9.5 — crypto/mlkem — ML-KEM post-quantum

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

**ML-KEM** (Module-Lattice-Based Key Encapsulation Mechanism), NIST'in post-quantum KEM standardıdır (eski adı Kyber). Go 1.26'da `crypto/mlkem` paketi eklendi.

```
KEM akışı
  1. Alıcı: (publicKey, privateKey) üret
  2. Gönderen: publicKey + Encapsulate → (ciphertext, sharedSecret)
  3. Alıcı: Decapsulate(ciphertext, privateKey) → sharedSecret
  4. sharedSecret → AEAD ile veri şifreleme
```

KEM doğrudan büyük mesaj şifrelemez — **paylaşılan gizli anahtar** üretir; asıl veri AES-GCM vb. ile şifrelenir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kuantum bilgisayarlar RSA/ECDH'yi kırabilir (gelecek). ML-KEM lattice problemlerine dayanır — kuantum dirençli.

| Parametre seti | Güvenlik seviyesi |
|----------------|-------------------|
| ML-KEM-768 | NIST Level 3 (genel öneri) |
| ML-KEM-1024 | Level 5 (yüksek güvenlik) |
| ML-KEM-512 | Level 1 (düşük, test) |

TLS 1.3 hibrit el sıkışmasında ML-KEM, HPKE suite'lerinde ve özel protokollerde kullanılır.

---

## 3. Nasıl Yapılır?

### Key generation ve encapsulation

```go
package main

import (
    "crypto/mlkem"
    "crypto/rand"
    "crypto/subtle"
    "fmt"
)

func main() {
    // ML-KEM-768 — dengeli güvenlik/performans
    decapsKey, err := mlkem.GenerateKey768()
    if err != nil {
        panic(err)
    }
    encapsKey := decapsKey.EncapsulationKey()

    // Gönderen tarafı: shared secret üret
    ciphertext, sharedSecretSender, err := encapsKey.Encapsulate(rand.Reader)
    if err != nil {
        panic(err)
    }

    // Alıcı tarafı: aynı shared secret
    sharedSecretReceiver, err := decapsKey.Decapsulate(ciphertext)
    if err != nil {
        panic(err)
    }

    fmt.Println("Eşit mi:", subtle.ConstantTimeCompare(
        sharedSecretSender, sharedSecretReceiver) == 1)
}
```

> API adları `go doc crypto/mlkem` ile doğrulanmalı — Go 1.26 release notes referans al.

### Shared secret ile AES-GCM şifreleme

```go
import (
    "crypto/aes"
    "crypto/cipher"
)

func encryptWithKEM(sharedSecret, plaintext, nonce []byte) ([]byte, error) {
    block, err := aes.NewCipher(sharedSecret[:32]) // KEM output uzunluğuna göre kırp
    if err != nil {
        return nil, err
    }
    gcm, err := cipher.NewGCM(block)
    if err != nil {
        return nil, err
    }
    return gcm.Seal(nil, nonce, plaintext, nil), nil
}
```

### Fiber key exchange endpoint

```go
app.Post("/kem/init", func(c fiber.Ctx) error {
    // Sunucu decaps key tutar; client'a encaps key verilir
    return c.JSON(fiber.Map{
        "encaps_key": base64.StdEncoding.EncodeToString(encapsKey.Bytes()),
    })
})

app.Post("/kem/complete", func(c fiber.Ctx) error {
    // Client ciphertext gönderir; sunucu decapsulate eder
    return c.SendStatus(fiber.StatusOK)
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. ML-KEM-768 key pair üret.
2. Encapsulate → Decapsulate; shared secret eşleşmesini doğrula.
3. Shared secret ile AES-GCM round-trip yap.
4. Yanlış ciphertext ile decapsulate — hata veya farklı secret gözlemle.
5. ML-KEM-512 vs 768 benchmark (opsiyonel).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| KEM output'u doğrudan mesaj sanmak | AEAD ile türetilmiş key kullan |
| ML-KEM-512'yi production'da | ML-KEM-768 minimum öneri |
| Private key'i client'a göndermek | Sadece encapsulation (public) key paylaş |
| Shared secret'ı loglamak | Asla; `runtime/secret` wipe |
| Klasik ECDH'yi tamamen kaldırmak | Hibrit mod — geçiş döneminde ikisi birlikte |

---

## 6. Mini Quiz

**S1:** ML-KEM ne tür kripto primitifidir?

**S2:** Encapsulate ne üretir?

**S3:** ML-KEM-768 ne önerilir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Key Encapsulation Mechanism (KEM) — kuantum dirençli paylaşılan gizli anahtar.

**C2:** ciphertext + sharedSecret (gönderen tarafında).

**C3:** Genel amaçlı production kullanım için NIST Level 3 dengeli seçenek.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** ML-KEM + AES-GCM mini protokol.

- Sunucu key pair oluştur; public key endpoint
- Client encapsulate → ciphertext + encrypted message gönder
- Sunucu decapsulate → mesajı çöz
- Sequence diagram (metin veya mermaid) çiz

**Başarı kriteri:** KEM adımını AEAD'den ayırt edip uçtan uca çalıştırabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.6 — Crypto API'lerde io.Reader kaldırılması — yeni kullanım](09-06-crypto-api-lerde-io-reader-kaldirilmasi-yeni-kullanim.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
