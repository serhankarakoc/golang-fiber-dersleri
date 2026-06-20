# Ders 5.4.1 — SSE (Server-Sent Events) — tek yönlü akış

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Modül 5.3

---

## 1. Bu Nedir?

**SSE**, sunucudan istemciye tek yönlü HTTP stream'dir. `Content-Type: text/event-stream` ve `data: ...\n\n` formatı. Tarayıcı `EventSource` API ile dinler.

WebSocket'ten farkı: sadece server→client; daha basit, HTTP proxy uyumlu.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Canlı bildirim, borsa fiyatı, log tail:

- WebSocket kadar ağır değil
- Otomatik reconnect (EventSource)
- Fiber'de handler uzun süre açık kalır

---

## 3. Nasıl Yapılır?

```go
app.Get("/events", func(c fiber.Ctx) error {
    c.Set("Content-Type", "text/event-stream")
    c.Set("Cache-Control", "no-cache")
    c.Set("Connection", "keep-alive")

    c.Context().SetBodyStreamWriter(func(w *bufio.Writer) {
        ticker := time.NewTicker(2 * time.Second)
        defer ticker.Stop()
        for i := 0; i < 10; i++ {
            select {
            case <-c.Context().Done():
                return
            case t := <-ticker.C:
                fmt.Fprintf(w, "data: %s\n\n", t.Format(time.RFC3339))
                w.Flush()
            }
        }
    })
    return nil
})
```

### İstemci (JS)

```javascript
const es = new EventSource("/events");
es.onmessage = (e) => console.log(e.data);
```

| SSE | WebSocket |
|-----|-----------|
| Tek yön | Çift yön |
| HTTP | Upgrade protokol |
| EventSource | WebSocket API |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-4-1 -Force
cd alistirmalar/ders-5-4-1
go mod init ders-5-4-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tek yönlü akış** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Flush unutma | Her event sonrası Flush |
| Context cancel yok | c.Context().Done() ile çık |
| Proxy buffering | X-Accel-Buffering: no (nginx) |
| SSE'ye client mesaj göndermeye çalışmak | WebSocket veya POST kullan |

---

## 6. Mini Quiz

**S1:** SSE content-type?

**S2:** Veri satır formatı?

**S3:** Ne zaman WebSocket?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** text/event-stream
**C2:** data: ...\n\n
**C3:** Çift yönlü gerekince

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

SSE ticker + EventSource HTML sayfası; disconnect cleanup doğrula.

---

## Sonraki Ders

→ [Ders 5.4.2 — WebSocket — çift yönlü iletişim](05-04-02-websocket-cift-yonlu-iletisim.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
