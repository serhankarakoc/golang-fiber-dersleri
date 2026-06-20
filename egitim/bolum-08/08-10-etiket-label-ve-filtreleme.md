# Ders 8.10 — Etiket (Label) ve Filtreleme

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.9

---

## 1. Bu Nedir?

**Label (etiket)**, task'ları kategorize eder: `bug`, `feature`, `urgent` gibi. Workspace bazlıdır — aynı isim farklı workspace'te tekrar kullanılabilir.

İlişki **çoka-çok** (`task_labels` junction tablosu):

```
labels ←── task_labels ──→ tasks
```

Filtreleme: "Şu label'a sahip tüm task'lar" sorgusu.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Görsel organizasyon (renk + isim)
- Çapraz filtre: `status=doing` + `label=bug`
- Raporlama: "Bu sprint'te kaç bug kapandı?"
- UX: Trello'daki renkli etiketlerin backend karşılığı

---

## 3. Nasıl Yapılır?

### Label CRUD

```go
// POST /workspaces/:wsID/labels
func (h *LabelHandler) Create(c fiber.Ctx) error {
    var in struct {
        Name  string `json:"name"`
        Color string `json:"color"` // #RRGGBB
    }
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }
    wsID, _ := uuid.Parse(c.Params("workspaceID"))
    label, err := h.svc.Create(c.Context(), wsID, in.Name, in.Color)
    if errors.Is(err, domain.ErrLabelExists) {
        return fiber.NewError(fiber.StatusConflict, "etiket zaten var")
    }
    return c.Status(fiber.StatusCreated).JSON(label)
}
```

### Task'a label ekleme

```go
// POST /workspaces/:wsID/tasks/:taskID/labels
func (h *LabelHandler) Attach(c fiber.Ctx) error {
    var in struct {
        LabelID uuid.UUID `json:"label_id"`
    }
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "label_id zorunlu")
    }
    taskID, _ := uuid.Parse(c.Params("taskID"))
    wsID, _ := uuid.Parse(c.Params("workspaceID"))

    // Label bu workspace'e ait mi?
    if err := h.svc.Attach(c.Context(), wsID, taskID, in.LabelID); err != nil {
        return err
    }
    return c.SendStatus(fiber.StatusNoContent)
}
```

### Filtreleme sorgusu

```sql
SELECT t.*
FROM tasks t
INNER JOIN task_labels tl ON tl.task_id = t.id
WHERE t.workspace_id = $1
  AND tl.label_id = $2
  AND ($3::text IS NULL OR t.status = $3)
ORDER BY t.position ASC;
```

### Handler — filtreli liste

```go
func (h *TaskHandler) List(c fiber.Ctx) error {
    wsID, _ := uuid.Parse(c.Params("workspaceID"))
    status := c.Query("status")
    labelID := c.Query("label_id")

    filter := domain.TaskFilter{
        WorkspaceID: wsID,
        Status:      optionalStatus(status),
        LabelID:     optionalUUID(labelID),
    }
    tasks, err := h.svc.List(c.Context(), filter)
    if err != nil {
        return err
    }
    return c.JSON(fiber.Map{"data": tasks})
}
```

### Response — task ile label'lar

```json
{
  "id": "...",
  "title": "Login hatası",
  "status": "doing",
  "labels": [
    {"id": "...", "name": "bug", "color": "#EF4444"}
  ]
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `bug` ve `feature` label'ı oluştur.
2. Task'a `bug` ekle; listede label görünsün.
3. `?label_id=<bug-uuid>` ile filtrele.
4. `?status=doing&label_id=<bug-uuid>` çapraz filtre.
5. Aynı label'ı iki kez ekle → conflict veya no-op.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Label'ı task tablosuna JSON kolon | Junction tablo — çoka-çok ilişki |
| Başka workspace'in label'ını attach | `labels.workspace_id` doğrula |
| Renk formatı kontrolsüz | `#RRGGBB` regex validate |
| N+1 sorgu (her task için label) | JOIN veya batch load |
| Label silinince yetim kayıt | `ON DELETE CASCADE` task_labels'da |

---

## 6. Mini Quiz

**S1:** `task_labels` tablosu hangi ilişki tipi?

**S2:** Label ismi global mi workspace bazlı mı unique?

**S3:** Çapraz filtre neden SQL JOIN gerektirir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Çoka-çok (many-to-many).

**C2:** Workspace bazlı: `UNIQUE(workspace_id, name)`.

**C3:** İki tablo koşulu aynı sorguda birleştirilmeli.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Label CRUD + attach/detach + filtreli task listesi. 3 test senaryosu.

Commit: `feat: labels and task filtering (ders 8.10)`

---

## Sonraki Ders

→ [Ders 8.11 — Yorum (comment) sistemi](08-11-yorum-comment-sistemi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
