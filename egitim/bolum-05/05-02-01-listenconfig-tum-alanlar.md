# Ders 5.2.1 — `ListenConfig` — tüm alanlar

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Modül 5.1; 2.1.7

---

## 1. Bu Nedir?

**ListenConfig**, Fiber v3'te `app.Listen(addr, cfg)` ile sunucu başlatma ayarlarını taşır. TLS, prefork, startup banner, listener override ve graceful davranış tek struct'ta toplanır.

v2'de dağınık olan `ListenTLS`, `Prefork` config vb. v3'te birleşmiştir.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Ortam bazlı dağıtım (dev/staging/prod) için tek kaynak:

- TLS dosya yolları vs TLSConfig struct
- EnablePrefork prod Linux'ta
- DisableStartupMessage container log gürültüsünü azaltır
- Listener custom (UNIX socket 5.2.6)

---

## 3. Nasıl Yapılır?

### ListenConfig alanları

| Alan | Açıklama |
|------|----------|
| `EnablePrefork` | Çoklu worker process |
| `EnablePrintListener` | Dinleme adresini logla |
| `DisableStartupMessage` | Fiber banner'ı kapat |
| `CertFile`, `CertKeyFile` | PEM dosya yolları (basit TLS) |
| `TLSConfig` | `*tls.Config` — gelişmiş TLS |
| `AutoTLS` | ACME / Let's Encrypt |
| `TLSMinVersion` | Minimum TLS sürümü |
| `Listener` | Özel `net.Listener` |
| `TLSListener` | Özel TLS listener |
| `BeforeListenHook` | Dinlemeden önce callback |
| `AfterListenHook` | Dinleme başladıktan sonra |

```go
cfg := fiber.ListenConfig{
    EnablePrefork:           false,
    DisableStartupMessage:   os.Getenv("ENV") == "prod",
    EnablePrintListener:     true,
    CertFile:                "./certs/server.crt",
    CertKeyFile:             "./certs/server.key",
    BeforeListenHook: func(addr string, cfg fiber.ListenConfig) error {
        log.Printf("dinleniyor: %s", addr)
        return nil
    },
}
app.Listen(":3443", cfg)
```

### Profil örneği

```go
func listenConfig(env string) fiber.ListenConfig {
    switch env {
    case "prod":
        return fiber.ListenConfig{
            EnablePrefork:         true,
            DisableStartupMessage:   true,
            TLSMinVersion:           tls.VersionTLS12,
        }
    default:
        return fiber.ListenConfig{EnablePrintListener: true}
    }
}
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-1 -Force
cd alistirmalar/ders-5-2-1
go mod init ders-5-2-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tüm alanlar** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| v2 Prefork config kullanmak | EnablePrefork ListenConfig'te |
| CertFile ve TLSConfig çakışması | Bir yöntem seç — genelde TLSConfig prod'da |
| Hook'ta blocking işlem | Hızlı doğrulama; ağır iş startup dışında |
| Relative cert path prod'da | Mutlak path veya secret mount |

---

## 6. Mini Quiz

**S1:** Prefork v3'te hangi alan?

**S2:** TLS dosya için hangi alanlar?

**S3:** BeforeListenHook ne zaman?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `EnablePrefork`
**C2:** `CertFile` ve `CertKeyFile`
**C3:** Listener bind öncesi

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

dev/staging/prod için üç ListenConfig profili + README tablosu (alan, değer, gerekçe).

---

## Sonraki Ders

→ [Ders 5.2.2 — TLS manuel yapılandırma — `TLSConfig`](05-02-02-tls-manuel-yapilandirma-tlsconfig.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
