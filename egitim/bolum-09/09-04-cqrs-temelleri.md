# Ders 9.4 — CQRS Temelleri

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 9.3

---

## 1. Bu Nedir?

**CQRS (Command Query Responsibility Segregation)**, yazma (command) ve okuma (query) modellerini ayırır.

```
Command: POST /tasks        → Write DB (normalize)
Query:   GET /tasks/board   → Read DB (denormalize, hızlı)
                ↑
         Event sync veya projection
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Okuma ve yazma farklı ölçeklenir (okuma 10x fazla)
- Karmaşık sorgular yazma modelini bozmaz
- Event sourcing ile birleşebilir
- TaskFlow kanban board'u: çok join vs tek read model

---

## 3. Nasıl Yapılır?

### Basit CQRS (aynı DB, farklı modeller)

```go
// Command side
type CreateTaskCommand struct {
    WorkspaceID uuid.UUID
    Title       string
}

func (h *TaskCommandHandler) Create(cmd CreateTaskCommand) error {
    task := domain.Task{...}
    if err := h.repo.Save(task); err != nil {
        return err
    }
    h.projector.Project(task) // read model güncelle
    return nil
}

// Query side
type TaskBoardView struct {
    Columns map[string][]TaskCard `json:"columns"`
}

func (h *TaskQueryHandler) GetBoard(workspaceID uuid.UUID) (*TaskBoardView, error) {
    return h.readRepo.GetBoard(workspaceID) // materialized view
}
```

### Read model tablosu

```sql
CREATE TABLE task_board_cache (
    workspace_id UUID NOT NULL,
    status       VARCHAR(20) NOT NULL,
    task_id      UUID NOT NULL,
    title        VARCHAR(200),
    assignee_name VARCHAR(100),
    labels       JSONB,
    position     INT,
    PRIMARY KEY (workspace_id, status, task_id)
);
```

### Projector

```go
func (p *TaskProjector) OnTaskCreated(e TaskCreatedEvent) {
    p.db.Exec(`INSERT INTO task_board_cache ...`, ...)
}

func (p *TaskProjector) OnTaskStatusChanged(e StatusChangedEvent) {
    p.db.Exec(`DELETE FROM task_board_cache WHERE task_id = $1`, e.TaskID)
    p.db.Exec(`INSERT INTO task_board_cache ...`, e.NewStatus, ...)
}
```

### Ne zaman CQRS?

| Uygula | Uygulama |
|--------|----------|
| Board/dashboard ağır sorgu | ✓ |
| Basit CRUD API | ✗ (over-engineering) |
| Read/write oranı > 10:1 | ✓ |
| Strong consistency her yerde şart | Dikkatli (eventual consistency) |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `task_board_cache` tablosu oluştur.
2. Task create/transition'da projector güncelle.
3. `GET /board` endpoint'i cache'ten oku; JOIN'siz hızlı yanıt.
4. Cache ile normalize tablo tutarlılığını karşılaştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her endpoint'e CQRS | Sadece hot read path |
| Projector hatası sessiz | Dead letter + retry |
| Eventual consistency görmezden gelmek | UI'da "güncelleniyor" veya kısa poll |
| İki DB senkron tutmaya çalışmak | Event-driven projection |
| CQRS = Event Sourcing sanmak | Ayrı kavramlar; birlikte kullanılabilir |

---

## 6. Mini Quiz

**S1:** Command ve query neden ayrılır?

**S2:** Read model eventual consistency ne demek?

**S3:** TaskFlow'da hangi endpoint CQRS adayı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Farklı optimizasyon ihtiyaçları; okuma denormalize, yazma normalize.

**C2:** Read model kısa süre eski veri gösterebilir; sonra senkron olur.

**C3:** Kanban board görünümü (`GET /board`).

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Task board read model + projector. Benchmark: JOIN list vs cache board.

---

## Sonraki Ders

→ [Ders 9.5 — Multi-tenant mimari](09-05-multi-tenant-mimari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
