# Ders 5.5.5 — Message queue: NATS / RabbitMQ (giriş)

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.5.4

---

## 1. Bu Nedir?

**Message queue**, producer (Fiber API) ile consumer (worker) arasında async tampon sağlar. **NATS** hafif pub/sub; **RabbitMQ** exchange/queue routing ile kurumsal messaging.

Fire-and-forget goroutine yerine kalıcı, retry destekli job kuyruğu.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Güvenilir async iş:

- API hızlı 202 döner — job queue'da
- Worker scale ayrı
- Retry, DLQ (dead letter queue)
- Crash sonrası mesaj kaybı azalır (persistency mode'a bağlı)

---

## 3. Nasıl Yapılır?

### NATS publish (Fiber handler)

```go
import "github.com/nats-io/nats.go"

nc, _ := nats.Connect(nats.DefaultURL)
defer nc.Close()

app.Post("/orders", func(c fiber.Ctx) error {
    body := c.Body()
    if err := nc.Publish("orders.created", body); err != nil {
        return err
    }
    return c.Status(202).JSON(fiber.Map{"status": "queued"})
})
```

### Worker (ayrı process)

```go
nc, _ := nats.Connect(nats.DefaultURL)
_, _ = nc.Subscribe("orders.created", func(m *nats.Msg) {
    slog.Info("process order", slog.ByteString("data", m.Data))
    // iş mantığı
})
select {}
```

### RabbitMQ (konsept)

```
Exchange (topic) → Queue → Consumer
Fiber POST → amqp.Publish → worker Consume
```

| Sistem | Güç |
|--------|-----|
| NATS | Düşük latency pub/sub |
| RabbitMQ | Routing, DLQ, kurumsal |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-5-5 -Force
cd alistirmalar/ders-5-5-5
go mod init ders-5-5-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Message queue: NATS / RabbitMQ (giriş)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sync publish handler'da ağır | Sadece enqueue; iş worker'da |
| Ack/retry yok | Production'da JetStream veya RabbitMQ ack |
| Mesaj schema yok | JSON contract + version |
| Queue consumer Fiber içinde scale | Ayrı worker deployment |

---

## 6. Mini Quiz

**S1:** NATS Publish ne?

**S2:** Neden queue?

**S3:** Fiber rolü?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Subject'e mesaj gönder
**C2:** Decouple + buffer + retry
**C3:** Producer — HTTP kabul, mesaj publish

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

NATS minimal order flow diyagramı + Fiber publish + worker subscribe kodu.

---

## Sonraki Ders

→ [Ders 5.5.6 — Email gönderme job'u örneği](05-05-06-email-gonderme-jobu-ornegi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
