# Ders 8.14 — Email Bildirimi (Background Job)

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.13

---

## 1. Bu Nedir?

**Background job**, HTTP isteği dışında arka planda çalışan işlerdir. TaskFlow'da: yorum eklendiğinde assignee'ye email gönder.

MVP mimarisi:

```
Comment Create → Event Bus → Email Worker (goroutine) → SMTP/Mailpit
```

Production alternatifleri: Redis queue, NATS, asynq kütüphanesi.

---

## 2. Neden Lazım?

- Email gönderimi 1-5 saniye sürebilir — HTTP isteğini bloklamamalı
- Retry mantığı ayrı katmanda
- SSE anlık, email kalıcı bildirim
- Kullanıcı offline iken bilgilendirme

---

## 3. Nasıl Yapılır?

### Mailpit (lokal SMTP test)

```powershell
docker run -d --name taskflow-mail -p 1025:1025 -p 8025:8025 axllent/mailpit
```

Web UI: http://localhost:8025

### Email job struct

```go
// internal/jobs/email_job.go
type EmailJob struct {
    To      string
    Subject string
    Body    string
}

type EmailWorker struct {
    queue  chan EmailJob
    sender EmailSender
}

func NewEmailWorker(sender EmailSender, buffer int) *EmailWorker {
    w := &EmailWorker{
        queue:  make(chan EmailJob, buffer),
        sender: sender,
    }
    go w.run()
    return w
}

func (w *EmailWorker) run() {
    for job := range w.queue {
        ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
        if err := w.sender.Send(ctx, job); err != nil {
            log.Printf("email failed to=%s: %v", job.To, err)
            // production: retry queue
        }
        cancel()
    }
}

func (w *EmailWorker) Enqueue(job EmailJob) {
    select {
    case w.queue <- job:
    default:
        log.Printf("email queue full, dropping to=%s", job.To)
    }
}
```

### SMTP sender

```go
// internal/email/smtp.go
import "net/smtp"

type SMTPSender struct {
    Host string
    Port int
    From string
}

func (s *SMTPSender) Send(ctx context.Context, job EmailJob) error {
    addr := fmt.Sprintf("%s:%d", s.Host, s.Port)
    msg := fmt.Sprintf("From: %s\r\nTo: %s\r\nSubject: %s\r\n\r\n%s",
        s.From, job.To, job.Subject, job.Body)
    return smtp.SendMail(addr, nil, s.From, []string{job.To}, []byte(msg))
}
```

### Event listener

```go
func (l *NotificationListener) OnCommentCreated(e events.Event) {
    payload := e.Payload.(map[string]any)
    taskID := payload["task_id"].(string)

    task, _ := l.tasks.FindByID(context.Background(), uuid.MustParse(taskID))
    if task.AssigneeID == nil {
        return
    }
    assignee, _ := l.users.FindByID(context.Background(), *task.AssigneeID)

    l.email.Enqueue(jobs.EmailJob{
        To:      assignee.Email,
        Subject: fmt.Sprintf("TaskFlow: %s görevine yeni yorum", task.Title),
        Body:    fmt.Sprintf("Görevinize yeni bir yorum eklendi.\n\nGörev: %s", task.Title),
    })
}
```

### main.go'da başlat

```go
emailWorker := jobs.NewEmailWorker(
    email.NewSMTPSender("localhost", 1025, "noreply@taskflow.local"),
    100,
)
listener := notifications.NewListener(emailWorker, taskRepo, userRepo)
eventBus.Register("comment.created", listener.OnCommentCreated)
```

### Config

```env
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_FROM=noreply@taskflow.local
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. Mailpit başlat; yorum ekle.
2. http://localhost:8025'te email'i gör.
3. Assignee olmayan task'a yorum → email gitmemeli.
4. Queue'yu bilerek doldur (buffer=1); drop logunu gör.
5. SMTP kapalıyken graceful error log.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| HTTP handler'da sync email | Worker queue kullan |
| Sınırsız queue (memory leak) | Buffered channel + drop/reject policy |
| HTML email XSS | Plain text MVP; HTML'de sanitize |
| Her event'e email | Kullanıcı tercihi/bildirim ayarı (gelecek) |
| Retry olmadan kaybetmek | Dead letter queue veya persistent queue |

---

## 6. Mini Quiz

**S1:** Email neden background job?

**S2:** Buffered channel dolunca ne olur?

**S3:** Mailpit production'da kullanılır mı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Uzun süren I/O HTTP yanıtını geciktirmemeli.

**C2:** Drop veya block policy; MVP'de drop + log.

**C3:** Hayır; sadece lokal geliştirme/test aracı.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Email worker + SMTP sender + comment.created listener. Mailpit ile e2e test.

Commit: `feat: background email notifications (ders 8.14)`

---

## Sonraki Ders

→ [Ders 8.15 — Rate limiting + cache + CORS + CSRF](08-15-rate-limiting-cache-cors-csrf.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
