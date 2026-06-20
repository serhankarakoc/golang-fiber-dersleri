# Ders 8.16 — Audit Log: Kim Ne Yaptı?

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.7

---

## 1. Bu Nedir?

**Audit log**, sistemdeki önemli değişikliklerin değiştirilemez kaydıdır:

```json
{
  "action": "task.status_changed",
  "user_id": "uuid",
  "workspace_id": "uuid",
  "entity_type": "task",
  "entity_id": "uuid",
  "metadata": {
    "from": "todo",
    "to": "doing"
  },
  "created_at": "2026-06-20T12:00:00Z"
}
```

Kim, ne zaman, neyi, nasıl değiştirdi — compliance ve debug için.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Güvenlik olaylarında geriye dönük izleme
- "Task kim tarafından silindi?" sorusu
- SOC2/GDPR audit trail gereksinimleri
- RBAC ihlali tespiti

---

## 3. Nasıl Yapılır?

### Domain

```go
type AuditEntry struct {
    ID          uuid.UUID
    WorkspaceID *uuid.UUID
    UserID      *uuid.UUID
    Action      string
    EntityType  string
    EntityID    *uuid.UUID
    Metadata    map[string]any
    CreatedAt   time.Time
}

const (
    ActionTaskCreated       = "task.created"
    ActionTaskStatusChanged = "task.status_changed"
    ActionTaskDeleted       = "task.deleted"
    ActionMemberInvited     = "member.invited"
    ActionWorkspaceDeleted  = "workspace.deleted"
)
```

### Repository

```go
func (r *AuditRepo) Insert(ctx context.Context, e domain.AuditEntry) error {
    meta, _ := json.Marshal(e.Metadata)
    _, err := r.pool.Exec(ctx, `
        INSERT INTO audit_logs (workspace_id, user_id, action, entity_type, entity_id, metadata)
        VALUES ($1, $2, $3, $4, $5, $6)
    `, e.WorkspaceID, e.UserID, e.Action, e.EntityType, e.EntityID, meta)
    return err
}
```

### Audit middleware (decorator pattern)

```go
// internal/audit/logger.go
type Auditor struct {
    repo AuditRepository
}

func (a *Auditor) Log(ctx context.Context, entry domain.AuditEntry) {
    go func() {
        ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
        defer cancel()
        if err := a.repo.Insert(ctx, entry); err != nil {
            log.Printf("audit log failed: %v", err)
        }
    }()
}
```

### Service entegrasyonu

```go
func (s *TaskService) Transition(ctx context.Context, userID, taskID uuid.UUID, action string) (*domain.Task, error) {
    task, err := s.repo.FindByID(ctx, taskID)
    if err != nil {
        return nil, err
    }
    oldStatus := task.Status

    task, err = s.doTransition(ctx, task, action)
    if err != nil {
        return nil, err
    }

    s.auditor.Log(ctx, domain.AuditEntry{
        WorkspaceID: &task.WorkspaceID,
        UserID:      &userID,
        Action:      domain.ActionTaskStatusChanged,
        EntityType:  "task",
        EntityID:    &task.ID,
        Metadata: map[string]any{
            "from": string(oldStatus),
            "to":   string(task.Status),
            "action": action,
        },
    })
    return task, nil
}
```

### List endpoint (admin only)

```go
// GET /workspaces/:wsID/audit-logs?limit=50&offset=0
func (h *AuditHandler) List(c fiber.Ctx) error {
    wsID, _ := uuid.Parse(c.Params("workspaceID"))
    limit := c.QueryInt("limit", 50)
    offset := c.QueryInt("offset", 0)

    logs, err := h.svc.ListByWorkspace(c.Context(), wsID, limit, offset)
    return c.JSON(fiber.Map{"data": logs})
}
```

### Hangi aksiyonlar loglanır?

| Aksiyon | Logla? |
|---------|--------|
| Task create/update/delete | ✓ |
| Status transition | ✓ |
| Member invite/role change | ✓ |
| Login başarılı/başarısız | ✓ (security) |
| GET list (okuma) | ✗ (gürültü) |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Task durumu değiştir → audit log'da `from/to` gör.
2. Admin ile audit listesi çek.
3. Viewer ile audit listesi → 403.
4. Workspace sil → cascade audit kayıtları `workspace_id` SET NULL ile kalır.
5. 50+ log → sayfalama çalışsın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her GET'i loglamak | Sadece yazma/değişiklik |
| Audit'i sync yapmak (yavaş) | Async goroutine + timeout |
| Metadata'da PII (şifre) | Hassas veri loglama |
| Log silmeye izin vermek | Append-only; delete endpoint yok |
| Timezone tutarsızlığı | UTC `TIMESTAMPTZ` |

---

## 6. Mini Quiz

**S1:** Audit log neden append-only?

**S2:** Okuma işlemleri neden loglanmaz?

**S3:** Async audit riski nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Geçmiş değiştirilemez olmalı; güven ve compliance.

**C2:** Hacim çok büyük; çoğu compliance okuma izlemez.

**C3:** Uygulama crash'inde son birkaç log kaybolabilir; kritikse sync veya queue.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Audit logger + task/member aksiyonları + admin list endpoint.

Commit: `feat: audit logging system (ders 8.16)`

---

## Sonraki Ders

→ [Ders 8.17 — OpenAPI/Swagger dokümantasyonu](08-17-openapi-swagger-dokumantasyonu.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
