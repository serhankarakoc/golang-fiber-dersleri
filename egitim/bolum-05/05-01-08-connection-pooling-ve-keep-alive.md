# Ders 5.1.8 — Connection pooling ve keep-alive

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Ders 5.1.7; 2.7

---

## 1. Bu Nedir?

**Connection pooling**, HTTP istemcisinin TCP bağlantılarını yeniden kullanmasıdır. **Keep-alive** (`Connection: keep-alive`) aynı TCP üzerinde birden fazla istek göndermeyi sağlar.

Fiber client (`AcquireClient`) fasthttp tabanlı pool yönetir; outbound microservice çağrılarında latency düşer.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Her istekte yeni TCP + TLS handshake pahalıdır:

- Microservice mesh'te binlerce internal call
- DB connection pool ayrı konu; HTTP pool da benzer mantık
- Keep-alive kapalıysa QPS tavanı erken gelir

---

## 3. Nasıl Yapılır?

### Fiber v3 client pool

```go
client := fiber.AcquireClient()
defer fiber.ReleaseClient(client)

client.SetBaseURL("http://api.internal:8080")
client.SetKeepAlive(true)
client.SetMaxConnsPerHost(256)
client.SetReadTimeout(5 * time.Second)

app.Get("/proxy/users", func(c fiber.Ctx) error {
    status, body, err := client.Get("/users")
    if err != nil {
        return err
    }
    c.Status(status)
    return c.Send(body)
})
```

### HostClient / LBClient (2.7.5)

```go
hc := fiber.NewHostClient(fiber.HostClientConfig{
    Host: "http://backend-a:8080",
})
// Yük dengeleme için LBClient
```

### Sunucu tarafı keep-alive

Fiber varsayılan olarak keep-alive destekler. Reverse proxy (nginx) `proxy_http_version 1.1` ve `Connection ""` ayarlarını kontrol et.

| Ayar | Etki |
|------|------|
| `SetKeepAlive(true)` | Bağlantı reuse |
| `SetMaxConnsPerHost` | Host başına eşzamanlı conn limiti |
| `SetReadTimeout` | Takılı conn önleme |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-1-8 -Force
cd alistirmalar/ders-5-1-8
go mod init ders-5-1-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Connection pooling ve keep-alive** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Her handler'da yeni http.Client | AcquireClient + ReleaseClient pattern |
| ReleaseClient unutmak | defer ile serbest bırak |
| Timeout ayarsız pool | Read/Write timeout zorunlu |
| Proxy keep-alive uyumsuzluğu | nginx/haproxy config kontrol |

---

## 6. Mini Quiz

**S1:** Keep-alive ne kazandırır?

**S2:** AcquireClient neden?

**S3:** MaxConnsPerHost ne yapar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** TCP/TLS handshake tekrarını azaltır
**C2:** Fiber client pool reuse
**C3:** Host başına conn üst sınırı

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

3 downstream servise LBClient ile round-robin proxy yaz; conn reuse metriklerini logla.

---

## Sonraki Ders

→ [Ders 5.1.9 — Load testing: `k6`, `vegeta`](05-01-09-load-testing-k6-vegeta.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
