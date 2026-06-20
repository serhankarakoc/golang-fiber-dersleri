# Ders 5.2.2 — TLS manuel yapılandırma — `TLSConfig`

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.2.1

---

## 1. Bu Nedir?

**TLSConfig** (`*crypto/tls.Config`), sertifika zinciri, cipher suite, client auth ve ALPN gibi gelişmiş TLS ayarlarını kontrol eder. Fiber v3'te `ListenConfig.TLSConfig` ile verilir.

Basit PEM dosyaları yetmezse (mTLS, custom CA, SNI) TLSConfig şarttır.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Güvenlik ve uyumluluk:

- Minimum TLS 1.2/1.3 zorunluluğu
- Kurumsal CA zinciri
- mTLS hazırlığı (5.2.5)
- HTTP/2 ALPN (`NextProtos`)

---

## 3. Nasıl Yapılır?

### TLSConfig ile dinleme

```go
cert, err := tls.LoadX509KeyPair("server.crt", "server.key")
if err != nil {
    log.Fatal(err)
}

tlsCfg := &tls.Config{
    Certificates: []tls.Certificate{cert},
    MinVersion:   tls.VersionTLS12,
    CurvePreferences: []tls.CurveID{tls.X25519, tls.CurveP256},
}

app := fiber.New()
app.Get("/", func(c fiber.Ctx) error { return c.SendString("secure") })

log.Fatal(app.Listen(":3443", fiber.ListenConfig{
    TLSConfig: tlsCfg,
}))
```

### Cipher ve versiyon

```go
tlsCfg := &tls.Config{
    MinVersion: tls.VersionTLS13,
    // Go 1.22+ varsayılan cipher'lar genelde yeterli
}
```

### Test

```bash
curl -vk https://localhost:3443/
openssl s_client -connect localhost:3443 -tls1_2
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-2 -Force
cd alistirmalar/ders-5-2-2
go mod init ders-5-2-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`TLSConfig`** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| CertFile + TLSConfig karışık kullanım | Tek yol seç |
| MinVersion ayarsız bırakmak | TLS 1.2+ zorunlu kıl |
| Self-signed cert prod'da | Gerçek CA veya internal PKI |
| Sertifika süresi izlenmiyor | Expiry alert kur |

---

## 6. Mini Quiz

**S1:** TLSConfig ne sağlar?

**S2:** MinVersion neden?

**S3:** LoadX509KeyPair ne yükler?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Gelişmiş TLS davranış kontrolü
**C2:** Eski zayıf protokolleri engellemek
**C3:** PEM cert + private key çifti

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TLS 1.3 zorunlu ListenConfig profili yaz; openssl ile doğrulama adımlarını README'ye ekle.

---

## Sonraki Ders

→ [Ders 5.2.3 — AutoTLS / ACME — Let's Encrypt otomatik sertifika](05-02-03-autotls-acme-lets-encrypt-otomatik-sertifika.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
