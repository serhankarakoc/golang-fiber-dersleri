# Ders 5.4.4 — Chat uygulaması örneği

🔴 **Seviye:** İleri  
**Süre:** ~60 dk  
**Ön koşul:** Ders 5.4.3

---

## 1. Bu Nedir?

Bu derste WebSocket tabanlı **oda (room) chat** uygulaması kuruyoruz: bağlantı hub'ı, kullanıcı adı, mesaj broadcast ve ayrılma olayları. Fiber v3 + websocket contrib.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Parçaları birleştirme pratiği:

- Hub pattern (register/unregister/broadcast)
- Concurrent connection yönetimi
- Graceful shutdown'da bağlantı kapatma

---

## 3. Nasıl Yapılır?

### Hub pattern

```go
type Client struct {
    conn *websocket.Conn
    send chan []byte
}

type Hub struct {
    clients    map[*Client]bool
    broadcast  chan []byte
    register   chan *Client
    unregister chan *Client
}

func (h *Hub) run() {
    for {
        select {
        case c := <-h.register:
            h.clients[c] = true
        case c := <-h.unregister:
            if _, ok := h.clients[c]; ok {
                delete(h.clients, c)
                close(c.send)
            }
        case msg := <-h.broadcast:
            for c := range h.clients {
                select {
                case c.send <- msg:
                default:
                    close(c.send)
                    delete(h.clients, c)
                }
            }
        }
    }
}
```

### Fiber route

```go
hub := &Hub{
    clients: make(map[*Client]bool),
    broadcast: make(chan []byte, 256),
    register: make(chan *Client),
    unregister: make(chan *Client),
}
go hub.run()

app.Get("/ws/chat", websocket.New(func(conn *websocket.Conn) {
    client := &Client{conn: conn, send: make(chan []byte, 256)}
    hub.register <- client
    defer func() { hub.unregister <- client }()
    go client.writePump()
    client.readPump(hub)
}))
```

Mesaj JSON: `{"user":"Ayşe","text":"selam"}`.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-4-4 -Force
cd alistirmalar/ders-5-4-4
go mod init ders-5-4-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Chat uygulaması örneği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hub goroutine tek — blocking | select loop ayrı goroutine |
| send channel buffer 0 | Deadlock riski — buffer ekle |
| Broadcast'te mutex yok map race | Hub tek goroutine'de map yönet |
| Shutdown hub'a sinyal yok | Context ile hub durdur |

---

## 6. Mini Quiz

**S1:** Hub ne yapar?

**S2:** Neden ayrı read/write pump?

**S3:** unregister neden?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Client register/broadcast merkezi
**C2:** Blocking read diğer client'ları bloke etmesin
**C3:** Leak ve kapalı conn'a yazmayı önler

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Tam chat demo: HTML UI + hub + kullanıcı adı; graceful shutdown ekle.

---

## Sonraki Ders

→ [Ders 5.4.5 — Bildirim sistemi örneği](05-04-05-bildirim-sistemi-ornegi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
