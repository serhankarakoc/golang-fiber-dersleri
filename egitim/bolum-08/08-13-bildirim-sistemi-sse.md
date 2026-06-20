# Ders 8.13 — Bildirim Sistemi (SSE)

🏆 **Seviye:** Uzman  
**Süre:** ~60 dakika  
**Ön koşul:** Ders 8.11 (event publish)

---

## 1. Bu Nedir?

**SSE (Server-Sent Events)**, sunucudan istemciye tek yönlü gerçek zamanlı veri akışıdır. WebSocket'ten farkı:

| | SSE | WebSocket |
|---|-----|-----------|
| Yön | Sunucu → istemci | Çift yönlü |
| Protokol | HTTP | WS upgrade |
| Yeniden bağlanma | Otomatik (EventSource) | Manuel |
| Kullanım | Bildirim, log stream | Chat, oyun |

TaskFlow'da: yorum eklendiğinde, task atandığında workspace üyelerine SSE event gider.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Kullanıcı sayfayı yenilemeden güncelleme görür
- WebSocket'e göre daha basit (HTTP üzerinde)
- Fiber v3 ile `c.Write()` ve `text/event-stream` desteklenir
- 8.14 email'in tamamlayıcısı (anında + kalıcı bildirim)

---

## 3. Nasıl Yapılır?

### Event bus (in-memory, MVP)

```go
// internal/events/bus.go
type Event struct {
    Type        string    `json:"type"`
    WorkspaceID string    `json:"workspace_id"`
    Payload     any       `json:"payload"`
    Timestamp   time.Time `json:"timestamp"`
}

type Bus struct {
    mu      sync.RWMutex
    clients map[string]map[chan Event]struct{} // workspaceID → subscribers
}

func NewBus() *Bus {
    return &Bus{clients: make(map[string]map[chan Event]struct{})}
}

func (b *Bus) Subscribe(workspaceID string) chan Event {
    ch := make(chan Event, 16)
    b.mu.Lock()
    defer b.mu.Unlock()
    if b.clients[workspaceID] == nil {
        b.clients[workspaceID] = make(map[chan Event]struct{})
    }
    b.clients[workspaceID][ch] = struct{}{}
    return ch
}

func (b *Bus) Publish(e Event) {
    b.mu.RLock()
    defer b.mu.RUnlock()
    for ch := range b.clients[e.WorkspaceID] {
        select {
        case ch <- e:
        default: // yavaş istemci — drop
        }
    }
}
```

### SSE Handler

```go
func (h *SSEHandler) Stream(c fiber.Ctx) error {
    workspaceID := c.Params("workspaceID")
    userID := c.Locals("userID").(string)

    // Üyelik kontrolü (RBAC middleware'den geçmiş olmalı)

    c.Set("Content-Type", "text/event-stream")
    c.Set("Cache-Control", "no-cache")
    c.Set("Connection", "keep-alive")

    ch := h.bus.Subscribe(workspaceID)
    defer func() {
        h.bus.Unsubscribe(workspaceID, ch)
        close(ch)
    }()

    heartbeat := time.NewTicker(30 * time.Second)
    defer heartbeat.Stop()

    notify := c.Context().Done()

    for {
        select {
        case <-notify:
            return nil
        case e := <-ch:
            data, _ := json.Marshal(e)
            fmt.Fprintf(c, "event: %s\n", e.Type)
            fmt.Fprintf(c, "data: %s\n\n", data)
            if err := c.Flush(); err != nil {
                return nil
            }
        case <-heartbeat.C:
            fmt.Fprintf(c, ": heartbeat\n\n")
            c.Flush()
        }
    }
}
```

### Event yayınlama (comment create'ten)

```go
bus.Publish(events.Event{
    Type:        "comment.created",
    WorkspaceID: task.WorkspaceID.String(),
    Payload: map[string]any{
        "task_id":    taskID,
        "comment_id": commentID,
        "author_id":  userID,
    },
    Timestamp: time.Now().UTC(),
})
```

### İstemci testi (curl)

```powershell
curl -N -H "Authorization: Bearer $TOKEN" `
  http://localhost:3000/api/v1/workspaces/$WS_ID/events
```

Başka terminalde yorum ekle → curl çıktısında event görünür.

### JavaScript istemci

```javascript
const es = new EventSource(`/api/v1/workspaces/${wsId}/events`, {
  headers: { Authorization: `Bearer ${token}` } // polyfill gerekebilir
});
es.addEventListener('comment.created', (e) => {
  const data = JSON.parse(e.data);
  console.log('Yeni yorum:', data);
});
```

> Not: Native EventSource Authorization header desteklemez; production'da query token veya cookie kullan.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. SSE stream aç; heartbeat her 30s gelsin.
2. Yorum ekle → `comment.created` event'i gör.
3. İki istemci aynı workspace'i dinlesin; ikisi de alsın.
4. Bağlantıyı kes; yeniden bağlan.
5. Üye olmayan workspace SSE → 403.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `Content-Type` eksik | `text/event-stream` zorunlu |
| Flush unutmak | Her event sonrası `c.Flush()` |
| Tüm kullanıcılara broadcast | Workspace bazlı kanal |
| Yavaş istemci tüm bus'ı bloklar | Buffered channel + drop policy |
| SSE'de binary veri | Base64 veya ayrı download URL |

---

## 6. Mini Quiz

**S1:** SSE mesaj formatı nasıldır?

**S2:** Heartbeat neden gerekli?

**S3:** In-memory bus production'da yeterli mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `event: tip\n data: json\n\n` (çift newline ile biter).

**C2:** Proxy/load balancer idle timeout'u önler.

**C3:** Hayır; çok instance'da Redis pub/sub veya NATS gerekir.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

SSE endpoint + event bus + comment.created entegrasyonu. curl ile canlı test.

Commit: `feat: SSE notification stream (ders 8.13)`

---

## Sonraki Ders

→ [Ders 8.14 — Email bildirimi (background job)](08-14-email-bildirimi-background-job.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
