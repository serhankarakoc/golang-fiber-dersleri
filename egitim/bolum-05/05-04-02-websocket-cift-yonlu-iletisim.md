# Ders 5.4.2 — WebSocket — çift yönlü iletişim

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.4.1

---

## 1. Bu Nedir?

**WebSocket**, tek TCP bağlantı üzerinde çift yönlü frame iletişimi sağlar. Fiber'de `github.com/gofiber/contrib/v3/websocket` paketi kullanılır.

Chat, oyun, collaborative edit gibi düşük gecikmeli çift yönlü senaryolar.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

SSE yetmez:

- İstemci sunucuya sık mesaj (typing indicator)
- Binary frame (oyun state)
- Subprotocol müzakereesi

---

## 3. Nasıl Yapılır?

```bash
go get github.com/gofiber/contrib/v3/websocket
```

```go
import "github.com/gofiber/contrib/v3/websocket"

app.Use("/ws", func(c fiber.Ctx) error {
    if websocket.IsWebSocketUpgrade(c) {
        return c.Next()
    }
    return fiber.ErrUpgradeRequired
})

app.Get("/ws", websocket.New(func(conn *websocket.Conn) {
    defer conn.Close()
    for {
        mt, msg, err := conn.ReadMessage()
        if err != nil {
            break
        }
        log.Printf("recv: %s", msg)
        if err := conn.WriteMessage(mt, append([]byte("echo: "), msg...)); err != nil {
            break
        }
    }
}))
```

### Test

```javascript
const ws = new WebSocket("ws://localhost:3000/ws");
ws.onopen = () => ws.send("merhaba");
ws.onmessage = (e) => console.log(e.data);
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-4-2 -Force
cd alistirmalar/ders-5-4-2
go mod init ders-5-4-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **çift yönlü iletişim** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Upgrade middleware eksik | IsWebSocketUpgrade kontrolü |
| ReadMessage loop'ta blocking forever | Ping/pong timeout ayarla |
| Global conn map race | sync.Map veya channel hub |
| Prefork + sticky session | LB cookie/ip hash |

---

## 6. Mini Quiz

**S1:** WebSocket upgrade ne?

**S2:** IsWebSocketUpgrade neden?

**S3:** SSE vs WS yön?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** HTTP'den WS protokolüne geçiş
**C2:** Geçersiz istekleri reddet
**C3:** SSE tek; WS çift yön

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Echo WebSocket servisi + basit HTML client; 5 mesajlı test logu.

---

## Sonraki Ders

→ [Ders 5.4.3 — Socket.io — event-based iletişim](05-04-03-socketio-event-based-iletisim.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
