# Ders 5.2.5 — Mutual TLS (mTLS)

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.2.4

---

## 1. Bu Nedir?

**mTLS**, hem sunucunun hem istemcinin sertifika sunarak kimlik doğrulamasıdır. `tls.Config.ClientAuth = tls.RequireAndVerifyClientCert` ile istemci cert zorunlu kılınır.

Servis-mesh ve zero-trust mimaride internal API'ler için yaygındır.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

API key yerine cert tabanlı kimlik:

- İstemci spoofing zorlaşır
- Cert rotation PKI ile yönetilir
- B2B entegrasyonlarda kurumsal standart

---

## 3. Nasıl Yapılır?

### Sunucu TLSConfig

```go
caCert, _ := os.ReadFile("ca.crt")
caPool := x509.NewCertPool()
caPool.AppendCertsFromPEM(caCert)

serverCert, _ := tls.LoadX509KeyPair("server.crt", "server.key")

tlsCfg := &tls.Config{
    Certificates: []tls.Certificate{serverCert},
    ClientCAs:    caPool,
    ClientAuth:   tls.RequireAndVerifyClientCert,
    MinVersion:   tls.VersionTLS12,
}

app.Listen(":3443", fiber.ListenConfig{TLSConfig: tlsCfg})
```

### İstemci curl

```bash
curl --cert client.crt --key client.key --cacert ca.crt https://localhost:3443/
```

### Fiber client (outbound mTLS)

```go
client := fiber.AcquireClient()
client.SetTLSConfig(&tls.Config{
    Certificates: []tls.Certificate{clientCert},
    RootCAs:      caPool,
})
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-5 -Force
cd alistirmalar/ders-5-2-5
go mod init ders-5-2-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Mutual TLS (mTLS)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ClientAuth VerifyClientCertIfGiven | RequireAndVerifyClientCert kullan |
| CA pool eksik | ClientCAs doğru yükle |
| Cert expiry izlenmiyor | Rotation takvimi |
| Private key repo'da | Secret manager kullan |

---

## 6. Mini Quiz

**S1:** mTLS farkı?

**S2:** ClientAuth değeri?

**S3:** ClientCAs ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İstemci de sertifika sunar
**C2:** RequireAndVerifyClientCert
**C3:** Güvenilen istemci CA pool'u

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

openssl ile 3 cert'li mTLS lab kur; adım adım README + Fiber ListenConfig kodu.

---

## Sonraki Ders

→ [Ders 5.2.6 — UNIX socket — `NetworkUnix`, `UnixSocketFileMode`](05-02-06-unix-socket-networkunix-unixsocketfilemode.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
