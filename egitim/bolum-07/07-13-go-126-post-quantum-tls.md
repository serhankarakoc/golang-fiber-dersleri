# Ders 7.13 — Go 1.26 Post-Quantum TLS

🔴 **Seviye:** İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Bölüm 5.2 (TLS), Ders 7.8

---

## 1. Bu Nedir?

**Post-quantum (PQ) kriptografi**, gelecekteki kuantum bilgisayarların klasik şifrelemeyi (RSA, ECDHE) kırmasına karşı dayanıklı algoritmalar kullanır.

Go 1.26 ile birlikte TLS stack'inde **hibrit (hybrid) key exchange** desteği gelmiştir:

```
Klasik ECDHE  +  Post-Quantum KEM (Key Encapsulation)
       ↓                    ↓
   Bugün güvenli      Gelecek kuantum saldırısına dayanıklı
```

Fiber API'niz HTTPS ile sunuluyorsa, TLS yapılandırmanız bu geçişe hazır olmalıdır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

"Harvest now, decrypt later" saldırısı:

```
Bugün: Saldırgan şifreli trafiği kaydeder
Gelecek: Kuantum bilgisayar ile decrypt eder
```

Uzun ömürlü veriler (finans, sağlık, devlet) için **bugünden PQ-hybrid TLS** planlamak mantıklıdır. Standartlar (IETF, NIST) hızla olgunlaşıyor.

---

## 3. Nasıl Yapılır?

### Go 1.26 TLS yapılandırması — hibrit mod

```go
// internal/server/tls.go
package server

import (
    "crypto/tls"
    "crypto/x509"
)

func NewTLSConfig(certFile, keyFile string) (*tls.Config, error) {
    cert, err := tls.LoadX509KeyPair(certFile, keyFile)
    if err != nil {
        return nil, err
    }

    cfg := &tls.Config{
        Certificates: []tls.Certificate{cert},
        MinVersion:   tls.VersionTLS13,

        // Go 1.26+: PQ hybrid key exchange tercih sırası
        // Not: Go sürümünüzdeki resmi dokümantasyondan
        // güncel CurvePreferences / PQ ayarlarını doğrulayın
        CurvePreferences: []tls.CurveID{
            tls.X25519MLKEM768, // Hibrit: X25519 + ML-KEM-768
            tls.X25519,
        },

        CipherSuites: nil, // TLS 1.3 — Go otomatik seçer
    }
    return cfg, nil
}
```

### Fiber ListenConfig ile TLS

```go
import "github.com/gofiber/fiber/v3"

func main() {
    tlsCfg, err := server.NewTLSConfig("certs/server.crt", "certs/server.key")
    if err != nil {
        log.Fatal(err)
    }

    app := fiber.New(fiber.Config{
        TLSConfig:    tlsCfg,
        TLSMinVersion: tls.VersionTLS13,
    })

    // routes...

    lnCfg := fiber.ListenConfig{
        TLSConfig: tlsCfg,
    }
    if err := app.Listen(":443", lnCfg); err != nil {
        log.Fatal(err)
    }
}
```

### Sertifika yönetimi — cert-manager (Kubernetes)

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: api-tls
spec:
  secretName: api-tls-secret
  issuerRef:
    name: letsencrypt-prod
    kind: ClusterIssuer
  dnsNames:
    - api.example.com
  privateKey:
    algorithm: ECDSA
    size: 256
```

Ingress TLS termination + backend mTLS (iç servisler):

```yaml
nginx.ingress.kubernetes.io/backend-protocol: "HTTPS"
nginx.ingress.kubernetes.io/proxy-ssl-verify: "on"
```

### mTLS — mutual TLS (servisler arası)

```go
func NewMTLSConfig(caFile, certFile, keyFile string) (*tls.Config, error) {
    caCert, err := os.ReadFile(caFile)
    if err != nil {
        return nil, err
    }
    caPool := x509.NewCertPool()
    caPool.AppendCertsFromPEM(caCert)

    cert, err := tls.LoadX509KeyPair(certFile, keyFile)
    if err != nil {
        return nil, err
    }

    return &tls.Config{
        Certificates: []tls.Certificate{cert},
        ClientCAs:    caPool,
        ClientAuth:   tls.RequireAndVerifyClientCert,
        MinVersion:   tls.VersionTLS13,
        CurvePreferences: []tls.CurveID{
            tls.X25519MLKEM768,
            tls.X25519,
        },
    }, nil
}
```

### TLS test

```powershell
# TLS versiyon ve cipher kontrol
openssl s_client -connect api.example.com:443 -tls1_3

# Qualys SSL Labs test (staging'de)
# https://www.ssllabs.com/ssltest/
```

### Geriye uyumluluk

Eski istemciler PQ curve desteklemeyebilir. `CurvePreferences` listesinde klasik curve fallback bırakın:

```go
CurvePreferences: []tls.CurveID{
    tls.X25519MLKEM768, // PQ destekleyen istemciler
    tls.X25519,         // Fallback
    tls.CurveP256,
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Lokal self-signed TLS ile Fiber HTTPS başlatın.
2. `MinVersion: TLS 1.3` zorunlu kılın; TLS 1.2 ile bağlantı reddedilsin.
3. Go 1.26 release notes'tan PQ curve adlarını doğrulayın.
4. Notları `notlarim/7.13.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| TLS 1.0/1.1 açık | MinVersion TLS 1.3 |
| Self-signed prod'da | Let's Encrypt / cert-manager |
| Sertifika expiry unutma | cert-manager auto-renew |
| PQ-only, fallback yok | Hybrid + klasik curve listesi |
| TLS termination'da backend HTTP | Internal mTLS veya private network |

---

## 6. Mini Quiz

**S1:** Post-quantum TLS neden "hibrit" denir?  
**S2:** TLS 1.3 neden minimum versiyon olmalı?  
**S3:** "Harvest now, decrypt later" nedir?  
**S4:** mTLS ne zaman gerekir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Klasik (ECDH) + PQ (ML-KEM) birlikte kullanılır; hem bugün hem gelecek güvenliği.  
**C2:** Eski protokoller bilinen zafiyetler içerir; 1.3 modern cipher zorunlu.  
**C3:** Şifreli trafiği bugün kaydet, kuantum ile yarın çöz — uzun vadeli gizlilik riski.  
**C4:** Servisler arası zero-trust; istemci sertifikası zorunlu (microservice mesh).

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** TLS 1.3 + PQ hybrid config. cert-manager ile otomatik sertifika. SSL Labs A+ hedefi dokümante et. Internal servisler için mTLS planı yaz.

---

## Sonraki Ders

→ [Ders 7.14 — `GOMAXPROCS`, resource limit, ulimit](07-14-gomaxprocs-resource-limit-ulimit.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
