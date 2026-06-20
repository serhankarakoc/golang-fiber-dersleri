# Ders 3.5.5 — Socket.io protokolü

🔴 **Seviye** | **Süre:** ~35 dk | **Modül:** Modül 3.5 | **Ön koşul:** Ders 3.5.4

---

## 1. Bu Nedir?

**Socket.io protokolü**: Socket.io protokol uyumluluğu. Contrib paketi — Fiber core dışı ekosistem.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Observability, gerçek zamanlı iletişim ve gelişmiş sıkıştırma prod ihtiyaçlarıdır; contrib resmi topluluk paketleridir.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/contrib/v3/socketio
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/contrib/v3/socketio"
)

func main() {
    app := fiber.New()
    io := socketio.New(); app.Route("/socket.io", io)
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `PingInterval` | Ping süresi | 25s |
| `PingTimeout` | Timeout | 60s |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-5-5 -Force
cd alistirmalar/ders-3-5-5
go mod init ders-3-5-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Socket.io protokolü** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Contrib sürüm uyumsuzluğu | Fiber v3 ile eşleşen contrib tag |
| Prod secret hardcode | Env kullan |
| WebSocket'te origin * | Origins kısıtla |

---

## 6. Mini Quiz

**S1:** Contrib vs core?
**S2:** otelfiber ne?
**S3:** brotli vs compress?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Core fiber repo; contrib ayrı modül
**C2:** OpenTelemetry trace middleware
**C3:** Brotli daha iyi oran, daha yavaş

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Socket.io protokolü PoC yaz; `notlarim/3-5-5.md` özetle.

---

## Sonraki Ders

→ [Ders 3.5.6](05-06-coklu-dil-destegi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
