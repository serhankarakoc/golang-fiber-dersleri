# Ders 3.2.6 — Helmet

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.2 | **Ön koşul:** Ders 3.2.5

---

## 1. Bu Nedir?

**Helmet**, XSS, clickjacking, MIME sniffing gibi saldırılara karşı güvenlik HTTP header'ları set eder.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Varsayılan Fiber yanıtı minimal header ile gelir; Helmet OWASP önerilerini otomatik uygular.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/helmet
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/helmet"
)

func main() {
    app := fiber.New()
    app.Use(helmet.New()) // varsayılan güvenlik header'ları
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `XSSProtection` | X-XSS-Protection | 0 |
| `ContentTypeNosniff` | X-Content-Type-Options | nosniff |
| `XFrameOptions` | X-Frame-Options | SAMEORIGIN |
| `ReferrerPolicy` | Referrer-Policy | no-referrer |
| `CrossOriginEmbedderPolicy` | COEP | require-corp |
| `CrossOriginOpenerPolicy` | COOP | same-origin |
| `CrossOriginResourcePolicy` | CORP | same-origin |
| `OriginAgentCluster` | Origin-Agent-Cluster | ?1 |
| `XDNSPrefetchControl` | X-DNS-Prefetch-Control | off |
| `XDownloadOptions` | X-Download-Options | noopen |
| `XPermittedCrossDomainPolicies` | X-Permitted-Cross-Domain-Policies | none |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-2-6 -Force
cd alistirmalar/ders-3-2-6
go mod init ders-3-2-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Helmet** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| API'de gereksiz katı COEP | Embed ihtiyacına göre gevşet |
| Helmet'i unutmak | Prod'da varsayılan ekle |

---

## 6. Mini Quiz

**S1:** X-Frame-Options ne?

**S2:** Route constraint ne zaman devreye girer?

**S3:** `RemoveRoute` sonrası ne yapmalısın?

**S4:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Clickjacking koruması

**C2:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C3:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C4:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Helmet middleware'ini projene ekle; config tablosundan 2 alanı değiştirip davranış farkını yaz.

---

## Sonraki Ders

→ [Ders 3.2.7](02-07-compress.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
