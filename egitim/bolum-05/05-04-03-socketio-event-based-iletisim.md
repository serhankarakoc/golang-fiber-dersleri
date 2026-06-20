# Ders 5.4.3 — Socket.io — event-based iletişim

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.4.2

---

## 1. Bu Nedir?

**Socket.io**, event adı + payload modeli üzerine kurulu gerçek zamanlı iletişim katmanıdır. Saf WebSocket yerine `emit/on` semantiği, odalar (rooms) ve fallback transport sunar.

Go tarafında `github.com/googollee/go-socket.io` veya Fiber adapter ile entegre edilir.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Event modeli okunabilirlik:

- `chat:message`, `user:join` gibi isimli olaylar
- Room broadcast (kanal bazlı)
- JS ekosistemi ile uyum (socket.io-client)

---

## 3. Nasıl Yapılır?

### Fiber + socket.io (konsept)

```go
import socketio "github.com/googollee/go-socket.io/v2"

server := socketio.NewServer(nil)

server.OnConnect("/", func(s socketio.Conn) error {
    s.SetContext("")
    log.Println("connected:", s.ID())
    return nil
})

server.OnEvent("/", "chat", func(s socketio.Conn, msg string) {
    server.BroadcastToRoom("/", "lobby", "chat", msg)
})

server.OnEvent("/", "join", func(s socketio.Conn, room string) {
    s.Join(room)
})

app.Get("/socket.io/*", adaptor.HTTPHandler(server))
app.Post("/socket.io/*", adaptor.HTTPHandler(server))
go server.Serve()
defer server.Close()
```

### İstemci

```javascript
import { io } from "socket.io-client";
const socket = io("http://localhost:3000");
socket.emit("join", "lobby");
socket.on("chat", (msg) => console.log(msg));
socket.emit("chat", "Merhaba oda!");
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-4-3 -Force
cd alistirmalar/ders-5-4-3
go mod init ders-5-4-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **event-based iletişim** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| HTTP handler GET/POST eksik | socket.io polling + ws path |
| Room join unutma | Broadcast boşa gider |
| Event isim typo | Contract dokümante et |
| go-socket.io sürüm uyumsuzluğu | client-server major uyumu |

---

## 6. Mini Quiz

**S1:** Socket.io emit ne?

**S2:** Room ne?

**S3:** Saf WS'den fark?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İsimli event + payload gönder
**C2:** Broadcast grubu
**C3:** Event API + fallback transport

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

lobby room + chat event minimal sunucu; 2 client senaryosu README'de.

---

## Sonraki Ders

→ [Ders 5.4.4 — Chat uygulaması örneği](05-04-04-chat-uygulamasi-ornegi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
