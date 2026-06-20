# Ders 8.9 — Task CRUD + Durum Makinesi (todo → doing → done)

🏆 **Seviye:** Uzman  
**Süre:** ~70 dakika  
**Ön koşul:** Ders 8.8

---

## 1. Bu Nedir?

**Task (görev)**, workspace içindeki temel iş birimidir. **Durum makinesi (state machine)**, task'ın hangi durumlara geçebileceğini kurallarla sınırlar.

```
     ┌──────┐    start     ┌───────┐   complete   ┌──────┐
     │ todo │ ──────────→  │ doing │ ──────────→  │ done │
     └──────┘              └───────┘              └──────┘
        ↑                      │
        └────── reopen ────────┘
```

Geçerli geçişler (MVP):

| From | To | Tetikleyici |
|------|-----|-------------|
| todo | doing | `start` |
| doing | done | `complete` |
| doing | todo | `reopen` |

`todo → done` veya `done → todo` **geçersiz** → HTTP 422.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- İş akışı tutarlılığı: "Bitmeden done yapılamaz"
- Raporlama: Durum bazlı filtre güvenilir
- Audit: Geçersiz geçiş denemeleri loglanabilir
- Frontend: Butonlar sadece geçerli geçişleri gösterir

---

## 3. Nasıl Yapılır?

### Domain

```go
type TaskStatus string

const (
    StatusTodo  TaskStatus = "todo"
    StatusDoing TaskStatus = "doing"
    StatusDone  TaskStatus = "done"
)

var validTransitions = map[TaskStatus][]TaskStatus{
    StatusTodo:  {StatusDoing},
    StatusDoing: {StatusDone, StatusTodo},
    StatusDone:  {}, // terminal (MVP)
}

func (s TaskStatus) CanTransitionTo(next TaskStatus) bool {
    allowed, ok := validTransitions[s]
    if !ok {
        return false
    }
    for _, a := range allowed {
        if a == next {
            return true
        }
    }
    return false
}
```

### Service — Create

```go
func (s *TaskService) Create(ctx context.Context, wsID, userID uuid.UUID, in CreateTaskInput) (*domain.Task, error) {
    return s.repo.Create(ctx, domain.Task{
        WorkspaceID: wsID,
        Title:       in.Title,
        Description: in.Description,
        Status:      domain.StatusTodo,
        CreatedBy:   userID,
        AssigneeID:  in.AssigneeID,
        Position:    in.Position,
    })
}
```

### Service — Transition

```go
func (s *TaskService) Transition(ctx context.Context, taskID uuid.UUID, action string) (*domain.Task, error) {
    task, err := s.repo.FindByID(ctx, taskID)
    if err != nil {
        return nil, err
    }

    var next domain.TaskStatus
    switch action {
    case "start":
        next = domain.StatusDoing
    case "complete":
        next = domain.StatusDone
    case "reopen":
        next = domain.StatusTodo
    default:
        return nil, domain.ErrInvalidAction
    }

    if !task.Status.CanTransitionTo(next) {
        return nil, domain.ErrInvalidTransition
    }

    task.Status = next
    return s.repo.Update(ctx, task)
}
```

### Handler

```go
func (h *TaskHandler) Create(c fiber.Ctx) error {
    var in CreateTaskInput
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }
    wsID, _ := uuid.Parse(c.Params("workspaceID"))
    userID, _ := uuid.Parse(c.Locals("userID").(string))

    task, err := h.svc.Create(c.Context(), wsID, userID, in)
    if err != nil {
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(task)
}

func (h *TaskHandler) Transition(c fiber.Ctx) error {
    taskID, err := uuid.Parse(c.Params("taskID"))
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz task id")
    }
    var in struct {
        Action string `json:"action"`
    }
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "action zorunlu")
    }

    task, err := h.svc.Transition(c.Context(), taskID, in.Action)
    if errors.Is(err, domain.ErrInvalidTransition) {
        return fiber.NewError(fiber.StatusUnprocessableEntity, "geçersiz durum geçişi")
    }
    return c.JSON(task)
}
```

### Endpoint tablosu

| Method | Path | Açıklama |
|--------|------|----------|
| GET | `/workspaces/:wsID/tasks` | Liste (filtre: `?status=todo`) |
| POST | `/workspaces/:wsID/tasks` | Oluştur |
| GET | `/workspaces/:wsID/tasks/:id` | Detay |
| PUT | `/workspaces/:wsID/tasks/:id` | Başlık/açıklama güncelle |
| DELETE | `/workspaces/:wsID/tasks/:id` | Sil |
| POST | `/workspaces/:wsID/tasks/:id/transition` | Durum geçişi |

### Liste filtresi

```go
func (r *TaskRepo) List(ctx context.Context, wsID uuid.UUID, status *domain.TaskStatus) ([]domain.Task, error) {
    q := `SELECT id, title, status, ... FROM tasks WHERE workspace_id = $1`
    args := []any{wsID}
    if status != nil {
        q += ` AND status = $2`
        args = append(args, *status)
    }
    q += ` ORDER BY position ASC, created_at DESC`
    // ...
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-8-9 -Force
cd alistirmalar/ders-8-9
go mod init ders-8-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Task CRUD + Durum Makinesi (todo → doing → done)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Status'u PUT body'den direkt değiştirmek | Ayrı transition endpoint |
| Geçiş kurallarını handler'da yazmak | Domain/service katmanında |
| Workspace ID eşleşmesini kontrol etmemek | Task'ın workspace_id'sini doğrula |
| Position sıralamasını unutmak | `ORDER BY position, created_at` |
| done'dan geri dönüş (MVP dışı) | Ayrı `reopen_from_done` action ekle veya reddet |

---

## 6. Mini Quiz

**S1:** Neden status PUT ile güncellenmez?

**S2:** `todo → done` neden 422 döner?

**S3:** `action` string mi enum mı olmalı?

**S4:** Transition endpoint HTTP metodu neden POST?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İş kuralı (geçiş doğrulama) ayrı operasyon gerektirir.

**C2:** Durum makinesinde doğrudan geçiş tanımlı değil.

**C3:** API'de string; domain'de enum/const ile validate.

**C4:** Durum değişimi bir "eylem"dir; idempotent olmayan state change.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

Task CRUD + transition endpoint + status filtresi. Test: geçerli/geçersiz geçiş, viewer 403.

Commit: `feat: task CRUD with state machine (ders 8.9)`

---

## Sonraki Ders

→ [Ders 8.10 — Etiket (label) ve filtreleme](08-10-etiket-label-ve-filtreleme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
