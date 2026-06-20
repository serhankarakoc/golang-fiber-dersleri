# Ders 1.9.3 — crypto/tls — post-quantum key exchange (varsayılan)

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

Go 1.26, TLS el sıkışmasında **post-quantum (kuantum sonrası) key exchange** algoritmalarını varsayılan cipher suite'lere ekledi. Klasik ECDHE'ye ek olarak ML-KEM tabanlı hibrit anahtar değişimi desteklenir.

```
TLS 1.3 el sıkışması
  ├── Klasik: X25519 / P-256 (bugün güvenli)
  └── Hibrit: + ML-KEM (gelecekteki kuantum bilgisayara hazırlık)
```

"Harvest now, decrypt later" tehdidi: Saldırgan bugün trafiği kaydeder, yarın kuantum ile çözer. Post-quantum KEM bunu zorlaştırır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Fiber API HTTPS ile sunuluyorsa TLS yapılandırması kritik:

| Tehdit | Post-quantum yanıt |
|--------|-------------------|
| Kuantum bilgisayar + Shor algoritması | KEM kuantum dirençli |
| Uzun ömürlü gizli veri | Bugünkü trafik yarın okunmasın |
| Regülasyon | NIST PQC standartları (ML-KEM) |

Go 1.26'da **ek kod yazmadan** güncellenmiş varsayılanlar devreye girer — ama sunucu/client sürümü ve sertifika yapılandırmasını bilmen gerekir.

---

## 3. Nasıl Yapılır?

### Fiber HTTPS sunucusu

```go
package main

import (
    "crypto/tls"
    "log"

    "github.com/gofiber/fiber/v2"
)

func main() {
    app := fiber.New()

    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Guvenli baglanti")
    })

    // Go 1.26 tls.Config varsayılanları post-quantum hibrit içerir
    cert, err := tls.LoadX509KeyPair("server.crt", "server.key")
    if err != nil {
        log.Fatal(err)
    }

    ln, err := tls.Listen("tcp", ":443", &tls.Config{
        Certificates: []tls.Certificate{cert},
        MinVersion:   tls.VersionTLS13,
    })
    if err != nil {
        log.Fatal(err)
    }

    log.Fatal(app.Listener(ln))
}
```

### TLS bağlantı bilgisini inceleme

```go
func handler(c fiber.Ctx) error {
    if c.Protocol() == "https" {
        // Fiber TLS state — underlying conn gerekirse custom listener
    }
    return c.JSON(fiber.Map{"tls": "aktif"})
}
```

### Test client — cipher suite gözlemi

```go
conn, err := tls.Dial("tcp", "localhost:443", &tls.Config{
    InsecureSkipVerify: true, // sadece test
})
if err != nil {
    log.Fatal(err)
}
defer conn.Close()
state := conn.ConnectionState()
fmt.Println("TLS versiyon:", tls.VersionName(state.Version))
fmt.Println("Cipher:", tls.CipherSuiteName(state.CipherSuite))
```

### openssl ile dış doğrulama

```powershell
openssl s_client -connect localhost:443 -tls1_3
```

El sıkışma çıktısında kullanılan grup ve cipher'ı kontrol et.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Self-signed sertifika oluştur (mkcert veya openssl).
2. Fiber HTTPS sunucusunu Go 1.26 ile başlat.
3. `openssl s_client` ile bağlan; TLS 1.3 doğrula.
4. Go 1.25 client ile bağlantı uyumluluğunu test et (varsa).
5. Release notes'tan post-quantum varsayılan değişikliğini oku; 3 madde özetle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| TLS 1.2'de takılı kalmak | MinVersion TLS 1.3 ayarla |
| Self-signed cert'i production'da | Let's Encrypt veya kurumsal CA |
| Eski Go client ile uyumsuzluk | Client'ları da güncelle |
| Post-quantum = sertifika değiştirme sanmak | Key exchange katmanı; cert ayrı konu |
| InsecureSkipVerify production'da | Sadece geliştirme testi |

---

## 6. Mini Quiz

**S1:** Post-quantum TLS ne tehdide karşı?

**S2:** Go 1.26'da ne varsayılan olarak değişti?

**S3:** TLS 1.3 neden tercih edilmeli?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** "Harvest now, decrypt later" — kuantum bilgisayarla gelecekte şifre çözme.

**C2:** TLS el sıkışmasına ML-KEM tabanlı hibrit key exchange eklendi.

**C3:** Daha güvenli varsayılanlar, daha hızlı el sıkışma, eski zayıf cipher'lar yok.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Local HTTPS Fiber API.

- TLS 1.3 zorunlu
- `/tls-info` endpoint — protokol ve cipher bilgisi (mümkünse)
- Post-quantum varsayılanların neden yeterli/eksik olduğuna dair 1 paragraf değerlendirme

**Başarı kriteri:** HTTPS üzerinden API'ye erişip TLS 1.3 kullanıldığını doğrulayabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.4 — crypto/hpke — hibrit şifreleme (RFC 9180)](09-04-crypto-hpke-hibrit-sifreleme-rfc-9180.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
