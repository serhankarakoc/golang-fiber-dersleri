# Ders 9.3 — Event-Driven Architecture (NATS Pub/Sub)

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.13–8.14

---

## 1. Bu Nedir?

**Event-driven architecture (EDA)**, servislerin doğrudan çağrı yerine **olay (event)** yayınlayıp dinlemesiyle çalışır.

```
task-service ──publish──→ [NATS: comment.created] ──subscribe──→ notify-service
                                                              └──→ audit-service
```

**NATS:** Hafif, yüksek performanslı mesaj broker (pub/sub, request/reply, JetStream).
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

- Servisler loosely coupled
- 8.13 in-memory bus çok instance'da çalışmaz → NATS çözüm
- Yeni consumer ekleme kolay (email, push, analytics)
- Spike absorption: kuyruk ile yük dengeleme

---

## 3. Nasıl Yapılır?

### NATS başlat

```powershell
docker run -d --name nats -p 4222:4222 nats:2-alpine -js
```

### Publisher (comment create sonrası)

```go
import "github.com/nats-io/nats.go"

type NATSPublisher struct {
    conn *nats.Conn
}

func (p *NATSPublisher) Publish(eventType string, data []byte) error {
    subject := "taskflow.events." + eventType
    return p.conn.Publish(subject, data)
}

// Kullanım
payload, _ := json.Marshal(map[string]any{
    "workspace_id": wsID,
    "task_id":      taskID,
    "comment_id":   commentID,
})
_ = publisher.Publish("comment.created", payload)
```

### Subscriber (notification service)

```go
func StartNotificationWorker(conn *nats.Conn, emailWorker *jobs.EmailWorker) {
    conn.Subscribe("taskflow.events.comment.created", func(msg *nats.Msg) {
        var e CommentCreatedEvent
        if err := json.Unmarshal(msg.Data, &e); err != nil {
            return
        }
        emailWorker.Enqueue(buildEmail(e))
    })
}
```

### JetStream (kalıcı kuyruk)

```go
js, _ := conn.JetStream()
js.AddStream(&nats.StreamConfig{
    Name:     "TASKFLOW",
    Subjects: []string{"taskflow.events.>"},
})
js.Publish("taskflow.events.comment.created", data)
```

### Event şeması (versiyonlu)

```json
{
  "event_id": "uuid",
  "event_type": "comment.created",
  "version": 1,
  "timestamp": "2026-06-20T12:00:00Z",
  "payload": { "task_id": "...", "comment_id": "..." }
}
```

### TaskFlow geçiş planı

```
Phase 1: In-memory bus (8.13) — tek instance
Phase 2: NATS pub/sub — çok instance SSE + email
Phase 3: JetStream — at-least-once delivery + retry
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. NATS docker; publisher + 2 subscriber (email stub, log).
2. Yorum event'i yayınla; iki subscriber alsın.
3. Subscriber kapalıyken event yayınla (core NATS) → kayıp; JetStream ile tekrar dene.
4. `nats sub "taskflow.events.>"` ile CLI dinle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Event şeması belirsiz | Versiyonlu JSON contract |
| Idempotency yok | `event_id` ile duplicate skip |
| Sync HTTP + async event karışık | Net sınır: command sync, side-effect async |
| NATS olmadan "EDA" | Gerçek broker veya outbox pattern |
| Ordering varsayımı | Partition key (workspace_id) ile sıralama |

---

## 6. Mini Quiz

**S1:** Pub/sub vs request/reply?

**S2:** JetStream neden gerekir?

**S3:** Idempotent consumer neden önemli?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Pub/sub tek yönlü broadcast; request/reply senkron cevap bekler.

**C2:** Mesaj kalıcılığı ve at-least-once delivery.

**C3:** Aynı event iki kez işlenebilir (retry); duplicate email önlenir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskFlow comment flow'unu NATS'a taşı. Publisher + email subscriber + README diyagram.

---

## Sonraki Ders

→ [Ders 9.4 — CQRS temelleri](09-04-cqrs-temelleri.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
