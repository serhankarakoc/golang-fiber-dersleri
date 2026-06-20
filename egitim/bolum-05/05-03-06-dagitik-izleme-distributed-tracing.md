# Ders 5.3.6 — Dağıtık izleme (distributed tracing)

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.3.5

---

## 1. Bu Nedir?

**Distributed tracing**, microservice zincirinde tek isteğin tüm hop'larını (API → auth → DB → queue) trace ID ile birleştirir. OTel trace context (`traceparent`) servisler arası propagate edilir.

Waterfall görünüm: hangi servis ne kadar sürdü, nerede hata oluştu.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Monolith log yeterli değil:

- 5 servisli checkout flow'da p99 şişmesi — hangi hop?
- Async worker span parent'a bağlanmalı
- Incident'te MTTR (Mean Time To Repair) kısalır

---

## 3. Nasıl Yapılır?

### İki servisli trace

**API (Fiber):**

```go
app.Use(otelfiber.Middleware())

app.Get("/order/:id", func(c fiber.Ctx) error {
    ctx := c.Context()
    client := fiber.AcquireClient()
    defer fiber.ReleaseClient(client)
    // trace context otomatik header'a enjekte edilir (OTel propagator)
    status, body, err := client.GetContext(ctx, "http://inventory:8080/stock/"+c.Params("id"))
    if err != nil {
        return err
    }
    c.Status(status)
    return c.Send(body)
})
```

**Inventory servisi:** Aynı otelfiber — parent span otomatik bağlanır.

### Context propagation

```go
otel.SetTextMapPropagator(propagation.TraceContext{})
```

| Bileşen | Rol |
|---------|-----|
| trace_id | Tüm span'ları birleştirir |
| span_id | Tek operasyon |
| parent span | Çağıran operasyon |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-6 -Force
cd alistirmalar/ders-5-3-6
go mod init ders-5-3-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Dağıtık izleme (distributed tracing)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Context downstream iletilmiyor | GetContext(ctx, ...) kullan |
| Propagator set edilmedi | TraceContext propagator |
| Async job parent span kopuk | Span link veya context inject |
| Sampling %100 prod | Head-based sampling düşün |

---

## 6. Mini Quiz

**S1:** trace_id ne?

**S2:** traceparent header?

**S3:** Waterfall ne gösterir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Dağıtık istek zinciri kimliği
**C2:** W3C trace context taşıyıcısı
**C3:** Span süreleri zaman çizelgesinde

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

2 servis + Jaeger waterfall ekranı; en yavaş span analizi (5 cümle).

---

## Sonraki Ders

→ [Ders 5.3.7 — Sentry ile hata raporlama](05-03-07-sentry-ile-hata-raporlama.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
