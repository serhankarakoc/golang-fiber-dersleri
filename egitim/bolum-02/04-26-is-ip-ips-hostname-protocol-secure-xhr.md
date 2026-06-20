# Ders 2.4.26 — Is, Ip, IPs, Hostname, Protocol, Secure, XHR

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.4.25

---

## 1. Bu Nedir?

İstek meta bilgisi: `IP()`/`IPs()` istemci adresi, `Hostname()` host, `Protocol()` http/https, `Secure()` TLS, `XHR()` Ajax isteği, `Is()` content-type/method kontrolü.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Rate limit, audit log ve güvenlik kuralları bu alanlara dayanır.
Proxy arkasında `IPs()` zinciri doğru yorumlanmalıdır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/meta", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "ip":       c.IP(),
        "ips":      c.IPs(),
        "host":     c.Hostname(),
        "proto":    c.Protocol(),
        "secure":   c.Secure(),
        "xhr":      c.XHR(),
        "isJson":   c.Is("json"),
        "isPost":   c.Is("POST"),
    })
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-2-4-26 -Force
cd alistirmalar/ders-2-4-26
go mod init ders-2-4-26
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Is, Ip, IPs, Hostname, Protocol, Secure, XHR** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| IP'yi spoof edilebilir header'dan körü körüne almak | Trusted proxy config kullan |
| Secure() false iken cookie Secure beklemek | TLS termination katmanını hesaba kat |

---

## 6. Mini Quiz

**S1:** XHR ne tespit eder?

**S2:** IPs() ne sağlar?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Ajax/fetch benzeri istek
**C2:** Proxy zincirindeki IP listesi

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Trusted proxy listesi ile gerçek client IP çıkaran middleware yaz.

---

## Sonraki Ders

→ [Ders 2.4.27 — Fresh, Stale, ETag](04-27-fresh-stale-etag-onbellek-kontrolu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
