# Ders 5.2.4 — TLS minimum versiyon (`TLSMinVersion`)

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Ders 5.2.3

---

## 1. Bu Nedir?

**TLSMinVersion**, Fiber `ListenConfig` üzerinden kabul edilen en düşük TLS protokol sürümünü belirler. TLS 1.0/1.1 artık güvensiz kabul edilir; 1.2 minimum, 1.3 tercih edilir.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Uyumluluk denetimleri (PCI-DSS, kurumsal policy) minimum TLS 1.2 ister. Eski istemci desteği ile güvenlik trade-off'u bilinçli yapılmalı.

---

## 3. Nasıl Yapılır?

```go
import "crypto/tls"

app.Listen(":3443", fiber.ListenConfig{
    CertFile:      "server.crt",
    CertKeyFile:   "server.key",
    TLSMinVersion: tls.VersionTLS12,
})

// veya TLSConfig içinde
tlsCfg := &tls.Config{
    MinVersion: tls.VersionTLS13,
}
app.Listen(":3443", fiber.ListenConfig{TLSConfig: tlsCfg})
```

### Doğrulama

```bash
openssl s_client -connect localhost:3443 -tls1_1
# handshake failure beklenir

openssl s_client -connect localhost:3443 -tls1_2
# başarılı
```

| Versiyon | Durum |
|----------|-------|
| TLS 1.0/1.1 | Kullanma |
| TLS 1.2 | Minimum kabul |
| TLS 1.3 | Önerilen |
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-4 -Force
cd alistirmalar/ders-5-2-4
go mod init ders-5-2-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **TLS minimum versiyon (`TLSMinVersion`)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| MinVersion ayarsız | Varsayılan yeter sanmak — explicit ayarla |
| TLSMinVersion vs TLSConfig.MinVersion çakışması | Tek kaynak kullan |
| Legacy client için 1.0 açık bırakmak | Risk kabul belgesi olmadan yapma |
| Test ortamında prod TLS farkı unutmak | Parity sağla |

---

## 6. Mini Quiz

**S1:** Önerilen minimum TLS?

**S2:** TLSMinVersion nerede?

**S3:** TLS 1.1 neden kapatılır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** TLS 1.2
**C2:** fiber.ListenConfig
**C3:** Bilinen zafiyetler, standart dışı

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TLS 1.2 ve 1.3 için ayrı test script'leri (openssl) + pass/fail tablosu.

---

## Sonraki Ders

→ [Ders 5.2.5 — Mutual TLS (mTLS)](05-02-05-mutual-tls-mtls.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
