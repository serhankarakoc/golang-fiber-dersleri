# Ders 8.7 — RBAC: admin, member, viewer Rolleri

🏆 **Seviye:** Uzman  
**Süre:** ~60 dakika  
**Ön koşul:** Ders 8.6

---

## 1. Bu Nedir?

**RBAC (Role-Based Access Control)**, kullanıcının workspace içindeki rolüne göre yetki verir. TaskFlow rolleri:

| Rol | Okuma | Yazma | Üye yönetimi | Workspace silme |
|-----|-------|-------|--------------|-----------------|
| **admin** | ✓ | ✓ | ✓ | ✓ |
| **member** | ✓ | ✓ | ✗ | ✗ |
| **viewer** | ✓ | ✗ | ✗ | ✗ |

Rol **global değil**, `workspace_members` tablosunda workspace bazlıdır. Ali bir workspace'te admin, başka birinde viewer olabilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- **En az yetki ilkesi:** Viewer yanlışlıkla task silmez
- **Ekip yönetimi:** Admin üye davet eder, rol değiştirir
- **Audit:** "Kim ne yaptı?" sorusunda rol bilgisi kritik
- **API güvenliği:** Frontend gizlese bile backend 403 dönmeli

---

## 3. Nasıl Yapılır?

### Domain

```go
// internal/domain/role.go
type Role string

const (
    RoleAdmin  Role = "admin"
    RoleMember Role = "member"
    RoleViewer Role = "viewer"
)

func (r Role) CanWrite() bool {
    return r == RoleAdmin || r == RoleMember
}

func (r Role) CanManageMembers() bool {
    return r == RoleAdmin
}
```

### Repository sorgusu

```go
func (r *MemberRepo) GetRole(ctx context.Context, workspaceID, userID uuid.UUID) (domain.Role, error) {
    var role string
    err := r.pool.QueryRow(ctx, `
        SELECT role FROM workspace_members
        WHERE workspace_id = $1 AND user_id = $2
    `, workspaceID, userID).Scan(&role)
    if err != nil {
        return "", domain.ErrNotMember
    }
    return domain.Role(role), nil
}
```

### RBAC Middleware

```go
// internal/middleware/rbac.go
type RBACOptions struct {
    RequireWrite  bool
    RequireAdmin  bool
}

func RBAC(members MemberRepository, opts RBACOptions) fiber.Handler {
    return func(c fiber.Ctx) error {
        userID, _ := uuid.Parse(c.Locals("userID").(string))
        workspaceID, err := uuid.Parse(c.Params("workspaceID"))
        if err != nil {
            return fiber.NewError(fiber.StatusBadRequest, "geçersiz workspace id")
        }

        role, err := members.GetRole(c.Context(), workspaceID, userID)
        if err != nil {
            return fiber.NewError(fiber.StatusForbidden, "bu workspace'e erişimin yok")
        }

        if opts.RequireAdmin && !role.CanManageMembers() {
            return fiber.NewError(fiber.StatusForbidden, "admin yetkisi gerekli")
        }
        if opts.RequireWrite && !role.CanWrite() {
            return fiber.NewError(fiber.StatusForbidden, "yazma yetkisi yok")
        }

        c.Locals("role", string(role))
        c.Locals("workspaceID", workspaceID.String())
        return c.Next()
    }
}
```

### Route kullanımı

```go
ws := protected.Group("/workspaces/:workspaceID")

// Herkes (üye olan) okuyabilir
ws.Get("/tasks", rbacRead, taskHandler.List)

// Yazma: admin + member
ws.Post("/tasks",
    middleware.RBAC(memberRepo, middleware.RBACOptions{RequireWrite: true}),
    taskHandler.Create,
)

// Admin only: üye davet
ws.Post("/members",
    middleware.RBAC(memberRepo, middleware.RBACOptions{RequireAdmin: true}),
    memberHandler.Invite,
)
```

### Üye davet handler

```go
func (h *MemberHandler) Invite(c fiber.Ctx) error {
    var in struct {
        Email string     `json:"email"`
        Role  domain.Role `json:"role"`
    }
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
    }
    if in.Role != domain.RoleMember && in.Role != domain.RoleViewer && in.Role != domain.RoleAdmin {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz rol")
    }
    workspaceID := c.Locals("workspaceID").(string)
    // email ile kullanıcı bul, workspace_members'a ekle
    return c.Status(fiber.StatusCreated).JSON(fiber.Map{"invited": in.Email})
}
```

### Workspace oluştururken otomatik admin

```go
func (s *WorkspaceService) Create(ctx context.Context, ownerID uuid.UUID, name string) (*domain.Workspace, error) {
    ws, err := s.repo.Create(ctx, name, ownerID)
    if err != nil {
        return nil, err
    }
    if err := s.members.Add(ctx, ws.ID, ownerID, domain.RoleAdmin); err != nil {
        return nil, err
    }
    return ws, nil
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. İki kullanıcı oluştur: Ali (admin), Veli (viewer olarak davet).
2. Veli ile `POST /tasks` → 403 bekle.
3. Veli ile `GET /tasks` → 200 bekle.
4. Ali ile Veli'nin rolünü `member` yap; Veli artık task oluşturabilsin.
5. Workspace üyesi olmayan kullanıcı → 403.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Rolü JWT claim'e koymak | Rol workspace bazlı; her istekte DB'den al |
| Sadece frontend'de gizlemek | Backend middleware zorunlu |
| `owner_id` ile admin karıştırmak | Owner devir edilse bile `workspace_members.role` esas |
| Viewer'a GET'te fazla veri | Response'ta hassas alanları filtrele |
| Admin sayısını sınırlamamak | Son admin silinmesin kontrolü ekle |

---

## 6. Mini Quiz

**S1:** Rol bilgisi neden JWT'de değil DB'de tutulur?

**S2:** Workspace oluşturan kullanıcının rolü ne olur?

**S3:** `RequireWrite` hangi rollere izin verir?

**S4:** Üye olmayan kullanıcı hangi HTTP kodunu alır?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Rol workspace'e göre değişir; token güncellenmeden rol değişemez.

**C2:** Otomatik `admin` (`workspace_members`'a eklenir).

**C3:** `admin` ve `member`.

**C4:** 403 Forbidden ("bu workspace'e erişimin yok").

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

1. `RBAC` middleware + `Role` domain tipi
2. Üye davet endpoint'i (admin only)
3. Workspace create → owner otomatik admin
4. Test: viewer POST 403, member POST 201

Commit: `feat: workspace RBAC middleware (ders 8.7)`

---

## Sonraki Ders

→ [Ders 8.8 — Workspace (çalışma alanı) CRUD](08-08-workspace-calisma-alani-crud.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
