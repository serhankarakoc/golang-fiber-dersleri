# Ders 5.2.3 — AutoTLS / ACME — Let's Encrypt otomatik sertifika

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.2.2

---

## 1. Bu Nedir?

**AutoTLS**, Fiber'ın ACME protokolü (Let's Encrypt vb.) ile otomatik sertifika alıp yenilemesidir. `ListenConfig.AutoTLS` yapılandırması ile etkinleştirilir.

Manuel cert yenileme operasyon yükünü azaltır — domain DNS ve 80/443 erişimi şart.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kısa ömürlü Let's Encrypt sertifikaları (90 gün) otomatik yenileme olmadan outage riski taşır. AutoTLS:

- İlk başlatmada cert alır
- Yenileme zamanı gelince otomatik günceller
- Staging ACME ile test edilebilir

---

## 3. Nasıl Yapılır?

### Temel AutoTLS

```go
app := fiber.New(fiber.Config{
    TrustedOrigins: []string{"https://api.example.com"},
})

cfg := fiber.ListenConfig{
    AutoTLS: &fiber.AutoTLSConfig{
        Domains: []string{"api.example.com"},
        Email:   "ops@example.com",
        // CacheDir: "./certs/acme", // yenileme cache
    },
}

log.Fatal(app.Listen(":443", cfg))
```

### Gereksinimler

| Gereksinim | Açıklama |
|------------|----------|
| Public DNS | Domain sunucuya çözülmeli |
| Port 80/443 | HTTP-01 veya TLS-ALPN challenge |
| Rate limit | Let's Encrypt staging ile test |

### Staging test

ACME staging endpoint kullan (Fiber/sertifikat sağlayıcı docs) — prod limitine takılma.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-3 -Force
cd alistirmalar/ders-5-2-3
go mod init ders-5-2-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Let's Encrypt otomatik sertifika** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Prod limitinde deneme | Staging ACME kullan |
| DNS propagation beklemeden panic | TTL ve propagation planla |
| AutoTLS + manuel CertFile karışımı | Tek strateji seç |
| Renewal failure alert yok | Cert expiry monitoring |

---

## 6. Mini Quiz

**S1:** AutoTLS ne protokol?

**S2:** Domains alanı ne?

**S3:** Neden staging?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** ACME (Let's Encrypt)
**C2:** Sertifika alınacak host listesi
**C3:** Rate limit ve güvenli test

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

AutoTLS config taslağı + deployment checklist (DNS, firewall, staging test).

---

## Sonraki Ders

→ [Ders 5.2.4 — TLS minimum versiyon (`TLSMinVersion`)](05-02-04-tls-minimum-versiyon-tlsminversion.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
