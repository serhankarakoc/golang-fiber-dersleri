# Ders 8.8 — Workspace (Çalışma Alanı) CRUD

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.7

---

## 1. Bu Nedir?

**Workspace**, TaskFlow'daki en üst organizasyon birimidir. Her workspace'in:

- Benzersiz `slug` (URL-dostu isim)
- Bir `owner` (ilk admin)
- Üye listesi (`workspace_members`)
- Kendi task, label, comment'leri

CRUD endpoint'leri:

| Method | Path | Yetki | Açıklama |
|--------|------|-------|----------|
| POST | `/api/v1/workspaces` | Auth | Yeni workspace |
| GET | `/api/v1/workspaces` | Auth | Kullanıcının workspace'leri |
| GET | `/api/v1/workspaces/:id` | Üye | Detay |
| PUT | `/api/v1/workspaces/:id` | Admin | Güncelle |
| DELETE | `/api/v1/workspaces/:id` | Admin | Sil (cascade) |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Workspace olmadan task'lar sahipsiz kalır. Multi-tenant yapının temel sınırı workspace'tir — tüm sorgular `workspace_id` filtresi içerir.

---

## 3. Nasıl Yapılır?

### Slug üretimi

```go
func Slugify(name string) string {
    s := strings.ToLower(name)
    s = regexp.MustCompile(`[^a-z0-9]+`).ReplaceAllString(s, "-")
    s = strings.Trim(s, "-")
    if len(s) > 80 {
        s = s[:80]
    }
    return s
}
```

### Service

```go
func (s *WorkspaceService) Create(ctx context.Context, userID uuid.UUID, name string) (*domain.Workspace, error) {
    slug := Slugify(name)
    exists, _ := s.repo.SlugExists(ctx, slug)
    if exists {
        slug = slug + "-" + uuid.New().String()[:8]
    }

    ws, err := s.repo.Create(ctx, domain.CreateWorkspaceInput{
        Name: name, Slug: slug, OwnerID: userID,
    })
    if err != nil {
        return nil, err
    }
    _ = s.members.Add(ctx, ws.ID, userID, domain.RoleAdmin)
    return ws, nil
}

func (s *WorkspaceService) ListForUser(ctx context.Context, userID uuid.UUID) ([]domain.Workspace, error) {
    return s.repo.ListByMember(ctx, userID)
}
```

### Handler

```go
func (h *WorkspaceHandler) Create(c fiber.Ctx) error {
    var in struct {
        Name string `json:"name"`
    }
    if err := c.Bind().Body(&in); err != nil || strings.TrimSpace(in.Name) == "" {
        return fiber.NewError(fiber.StatusBadRequest, "name zorunlu")
    }
    userID, _ := uuid.Parse(c.Locals("userID").(string))
    ws, err := h.svc.Create(c.Context(), userID, in.Name)
    if err != nil {
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(ws)
}

func (h *WorkspaceHandler) List(c fiber.Ctx) error {
    userID, _ := uuid.Parse(c.Locals("userID").(string))
    list, err := h.svc.ListForUser(c.Context(), userID)
    if err != nil {
        return err
    }
    return c.JSON(fiber.Map{"data": list, "total": len(list)})
}
```

### Route

```go
protected.Post("/workspaces", wsHandler.Create)
protected.Get("/workspaces", wsHandler.List)

wsGroup := protected.Group("/workspaces/:workspaceID",
    middleware.RBAC(memberRepo, middleware.RBACOptions{}), // sadece üyelik kontrolü
)
wsGroup.Get("/", wsHandler.Get)
wsGroup.Put("/", middleware.RBAC(memberRepo, middleware.RBACOptions{RequireAdmin: true}), wsHandler.Update)
wsGroup.Delete("/", middleware.RBAC(memberRepo, middleware.RBACOptions{RequireAdmin: true}), wsHandler.Delete)
```

### Response örneği

```json
{
  "id": "a1b2c3d4-...",
  "name": "Acme Proje",
  "slug": "acme-proje",
  "owner_id": "user-uuid",
  "created_at": "2026-06-20T10:00:00Z"
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Workspace oluştur; slug'un otomatik üretildiğini doğrula.
2. Aynı isimle ikinci workspace — slug'un farklı olduğunu gör.
3. List endpoint'inde sadece üye olduğun workspace'leri gör.
4. Viewer ile PUT dene → 403.
5. Admin ile DELETE → workspace + task'lar silinsin (cascade).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Slug çakışması | Unique constraint + suffix ekle |
| Tüm workspace'leri listelemek | Sadece `workspace_members`'daki kayıtlar |
| ID yerine slug ile erişim karışıklığı | API'de UUID kullan; slug ayrı alan |
| Delete'te soft delete unutmak | MVP'de hard delete + cascade yeterli |
| Owner'ı members'a eklememek | Create'te otomatik admin ekle |

---

## 6. Mini Quiz

**S1:** Slug neden gerekli?

**S2:** Workspace silme hangi role açık?

**S3:** `List` endpoint'i neden tüm DB'yi döndürmez?

**S4:** CASCADE ne işe yarar?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İnsan okunur URL/arama; gelecekte slug routing için.

**C2:** Sadece `admin`.

**C3:** Kullanıcı sadece üyesi olduğu workspace'leri görmeli.

**C4:** Workspace silinince bağlı task/label/comment otomatik silinir.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

Tam workspace CRUD + slug üretimi + otomatik admin üyelik. En az 4 integration test.

Commit: `feat: workspace CRUD endpoints (ders 8.8)`

---

## Sonraki Ders

→ [Ders 8.9 — Task CRUD + durum makinesi](08-09-task-gorev-crud-durum-makinesi-todo-doing-done.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
