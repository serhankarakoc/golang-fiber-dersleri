# Ders 5.2.8 — Proxy arkasında çalışma — `X-Forwarded-*`

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.2.7

---

## 1. Bu Nedir?

Reverse proxy (nginx, Traefik, Cloudflare) arkasında Fiber çalışırken gerçek istemci IP ve protokol `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host` header'larında gelir.

Fiber `EnableTrustedProxyCheck` ve `TrustedProxies` ile bu header'lara güvenilir kaynaklardan mı gelindiğini kontrol eder.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Proxy olmadan:

- `c.IP()` proxy IP'si döner — rate limit yanlış hedefler
- HTTPS redirect HTTP sanır
- Audit log'lar yanlış istemci kaydeder

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{
    EnableTrustedProxyCheck: true,
    TrustedProxies: []string{
        "127.0.0.1",
        "10.0.0.0/8",
        "::1",
    },
    ProxyHeader: fiber.HeaderXForwardedFor,
})

app.Get("/whoami", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "ip":       c.IP(),
        "protocol": c.Protocol(),
        "hostname": c.Hostname(),
    })
})
```

### nginx header'ları

```nginx
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header Host $host;
```

| Header | Bilgi |
|--------|-------|
| X-Forwarded-For | İstemci IP zinciri |
| X-Forwarded-Proto | http/https |
| X-Forwarded-Host | Orijinal host |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-8 -Force
cd alistirmalar/ders-5-2-8
go mod init ders-5-2-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`X-Forwarded-*`** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| TrustedProxies olmadan header'a güvenmek | Spoof riski — IP allowlist |
| EnableTrustedProxyCheck kapalı prod | Proxy arkasında aç |
| Çift proxy zinciri unutulması | X-Forwarded-For parse kuralları |
| Cloudflare IP listesi güncel değil | Sağlayıcı CIDR güncelle |

---

## 6. Mini Quiz

**S1:** c.IP() proxy'de neden yanlış?

**S2:** TrustedProxies ne?

**S3:** X-Forwarded-Proto ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Doğrudan bağlantı proxy'den gelir
**C2:** Güvenilen proxy IP/CIDR listesi
**C3:** Orijinal şema http/https

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

nginx + Fiber docker-compose; spoof header test senaryosu dokümante et.

---

## Sonraki Ders

→ [Ders 5.2.9 — Graceful shutdown — `ShutdownWithContext`, timeout](05-02-09-graceful-shutdown-shutdownwithcontext-timeout.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
