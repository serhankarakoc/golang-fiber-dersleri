# Ders 8.11 — Yorum (Comment) Sistemi

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 8.10

---

## 1. Bu Nedir?

**Comment**, task üzerinde ekip iletişimini sağlar. Her yorum:

- Bir `task_id`'ye bağlı
- `user_id` (yazan kişi)
- `body` (metin içerik)
- `created_at` (düzenleme MVP'de yok)

Endpoint'ler:

| Method | Path | Yetki |
|--------|------|-------|
| GET | `.../tasks/:taskID/comments` | Üye (okuma) |
| POST | `.../tasks/:taskID/comments` | member/admin |
| DELETE | `.../comments/:commentID` | Yazan veya admin |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- İş bağlamını task'ta tutar
- 8.13 SSE bildiriminin tetikleyicisi ("yeni yorum")
- 8.14 email bildiriminin kaynağı
- Audit: Kim ne zaman ne dedi?

---

## 3. Nasıl Yapılır?

### Service

```go
func (s *CommentService) Create(ctx context.Context, taskID, userID uuid.UUID, body string) (*domain.Comment, error) {
    body = strings.TrimSpace(body)
    if body == "" {
        return nil, domain.ErrEmptyComment
    }
    if len(body) > 5000 {
        return nil, domain.ErrCommentTooLong
    }

    task, err := s.tasks.FindByID(ctx, taskID)
    if err != nil {
        return nil, err
    }

    comment, err := s.repo.Create(ctx, domain.Comment{
        TaskID:  taskID,
        UserID:  userID,
        Body:    body,
    })
    if err != nil {
        return nil, err
    }

    // 8.13'te SSE event yayınlanacak
    s.events.Publish(domain.EventCommentCreated{
        WorkspaceID: task.WorkspaceID,
        TaskID:      taskID,
        CommentID:   comment.ID,
        AuthorID:    userID,
    })

    return comment, nil
}
```

### Handler

```go
func (h *CommentHandler) List(c fiber.Ctx) error {
    taskID, _ := uuid.Parse(c.Params("taskID"))
    comments, err := h.svc.ListByTask(c.Context(), taskID)
    if err != nil {
        return err
    }
    return c.JSON(fiber.Map{"data": comments})
}

func (h *CommentHandler) Create(c fiber.Ctx) error {
    taskID, _ := uuid.Parse(c.Params("taskID"))
    userID, _ := uuid.Parse(c.Locals("userID").(string))

    var in struct {
        Body string `json:"body"`
    }
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }

    comment, err := h.svc.Create(c.Context(), taskID, userID, in.Body)
    if errors.Is(err, domain.ErrEmptyComment) {
        return fiber.NewError(fiber.StatusBadRequest, "yorum boş olamaz")
    }
    return c.Status(fiber.StatusCreated).JSON(comment)
}
```

### Response — author bilgisi

```go
type CommentResponse struct {
    ID        uuid.UUID `json:"id"`
    Body      string    `json:"body"`
    CreatedAt time.Time `json:"created_at"`
    Author    struct {
        ID   uuid.UUID `json:"id"`
        Name string    `json:"name"`
    } `json:"author"`
}
```

JOIN ile author name çek:

```sql
SELECT c.id, c.body, c.created_at, u.id, u.name
FROM comments c
JOIN users u ON u.id = c.user_id
WHERE c.task_id = $1
ORDER BY c.created_at ASC;
```

### XSS koruması

Markdown render frontend'de yapılacaksa backend'de:

```go
import "html"

body = html.EscapeString(body) // düz metin sakla
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-8-11 -Force
cd alistirmalar/ders-8-11
go mod init ders-8-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Yorum (Comment) Sistemi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Task workspace doğrulaması atlama | Task'ın workspace_id'sini RBAC ile kontrol et |
| Silme yetkisini herkese açmak | Yazar veya admin |
| Sayfalama unutmak | `?page=1&limit=20` ekle |
| HTML injection | Escape veya sanitize |
| Event publish'i unutmak | SSE/email için domain event yayınla |

---

## 6. Mini Quiz

**S1:** Yorum silme yetkisi kimde?

**S2:** Neden `created_at ASC` sıralama?

**S3:** Comment create neden event publish eder?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Yorumun yazarı veya workspace admin'i.

**C2:** Konuşma akışı kronolojik okunmalı.

**C3:** SSE ve email bildirimleri bu event'i dinler.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Comment CRUD + author JOIN + event publish stub. Viewer 403 testi.

Commit: `feat: task comment system (ders 8.11)`

---

## Sonraki Ders

→ [Ders 8.12 — Dosya eki yükleme (S3/MinIO)](08-12-dosya-eki-yukleme-s3-minio.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
