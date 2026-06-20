# Ders 1.9.6 — Crypto API'lerde io.Reader kaldırılması — yeni kullanım

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

Go 1.26, birçok `crypto` API'sinden **`io.Reader` tabanlı rastgelelik** parametresini kaldırdı veya sadeleştirdi. Artık paketler dahili olarak `crypto/rand` kullanır — dışarıdan `rand.Reader` geçirmene gerek kalmaz.

```
Eski (Go 1.25)     →  rsa.GenerateKey(rand.Reader, 2048)
Yeni (Go 1.26)     →  rsa.GenerateKey(2048)  // dahili crypto/rand
```

Amaç: Yanlışlıkla `math/rand` veya zayıf kaynak geçirme riskini ortadan kaldırmak.

---

## 2. Neden Lazım?

| Eski risk | Yeni davranış |
|-----------|---------------|
| `rand.Reader` yerine `strings.NewReader` | Derleme hatası veya kaldırılmış imza |
| Test'te mock reader karmaşıklığı | `testing/cryptotest` ile deterministik test (1.9.7) |
| Tutarsız API yüzeyi | Tek güvenli kaynak: crypto/rand |

Fiber projende eski imzalar varsa Go 1.26'ya geçişte derleme hataları alırsın — bilinçli migration gerekir.

---

## 3. Nasıl Yapılır?

### RSA key generation

```go
// Go 1.26 — Reader parametresi yok
import "crypto/rsa"

key, err := rsa.GenerateKey(2048)
if err != nil {
    return err
}
```

### ECDSA / Ed25519

```go
import (
    "crypto/ecdsa"
    "crypto/ed25519"
    "crypto/elliptic"
)

// ECDSA
ecKey, err := ecdsa.GenerateKey(elliptic.P256())

// Ed25519
pub, priv, err := ed25519.GenerateKey()
```

### TLS certificate helper

```go
import (
    "crypto/rand" // hâlâ doğrudan byte ihtiyacında
    "crypto/rsa"
    "crypto/x509"
)

key, err := rsa.GenerateKey(2048)
if err != nil {
    return err
}

template := x509.Certificate{ /* ... */ }
certDER, err := x509.CreateCertificate(template, template, &key.PublicKey, key)
_ = certDER
```

### Kendi kodunda migration checklist

```go
// ❌ Eski pattern — Go 1.26'da derlenmeyebilir
// key, _ := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)

// ✅ Yeni pattern
key, _ := ecdsa.GenerateKey(elliptic.P256())
```

### Hâlâ `crypto/rand` ne zaman?

Doğrudan byte okuma — token, salt, nonce:

```go
nonce := make([]byte, 12)
if _, err := rand.Read(nonce); err != nil {
    return err
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Projende `GenerateKey(.*rand.Reader` araması yap.
2. Her eşleşmeyi Go 1.26 imzasına güncelle.
3. `go build ./...` ile derleme doğrula.
4. `go fix ./...` çalıştır — otomatik dönüşüm önerileri var mı bak.
5. Test suite'i çalıştır; crypto testleri geçiyor mu kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Eski imzayı kopyala-yapıştır | Release notes migration tablosu |
| `math/rand` inject etmeye çalışmak | Artık desteklenmiyor; cryptotest kullan |
| Tüm `rand.Read` çağrılarını silmek | Sadece GenerateKey API'leri değişti |
| Third-party lib eski imza | Kütüphane güncelle veya fork |
| Test'te determinism kaybı | `testing/cryptotest` (sonraki ders) |

---

## 6. Mini Quiz

**S1:** Go 1.26 crypto API değişikliğinin amacı nedir?

**S2:** `rsa.GenerateKey` yeni imzası nasıl?

**S3:** `crypto/rand.Read` hâlâ gerekli mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Zayıf/yanlış randomness kaynağı geçirme riskini kaldırmak; dahili crypto/rand kullanımı.

**C2:** `rsa.GenerateKey(2048)` — Reader parametresi yok.

**C3:** Evet — nonce, salt, token gibi doğrudan byte ihtiyaçlarında.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Crypto migration PR simülasyonu.

- Eski imzalı 3 fonksiyon içeren mini modül yaz (yorum olarak eski hali)
- Go 1.26 imzalarına güncelle
- Migration notu: değişen fonksiyon listesi + neden (5 madde)

**Başarı kriteri:** Projede eski Reader parametreli crypto çağrısı kalmadığını `grep` ile doğrulayabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.7 — testing/cryptotest — deterministik test](09-07-testing-cryptotest-deterministik-test.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
