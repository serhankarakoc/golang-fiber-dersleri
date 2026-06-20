# Ders 8.2 — Mimari Diyagram ve ER Şeması

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.1

---

## 1. Bu Nedir?

**Mimari diyagram**, sistemin bileşenlerini ve aralarındaki iletişimi gösterir. **ER (Entity-Relationship) şeması** ise veritabanı tablolarını ve ilişkilerini tanımlar.

TaskFlow katmanlı mimarisi:

```
İstemci (curl/Postman/Frontend)
        ↓ HTTP
┌───────────────────────────────────┐
│  Fiber v3 — HTTP Katmanı          │
│  Handler → Middleware → Router    │
└───────────────┬───────────────────┘
                ↓
┌───────────────────────────────────┐
│  Service Katmanı (iş kuralları)   │
│  AuthService, TaskService, ...    │
└───────────────┬───────────────────┘
                ↓
┌───────────────────────────────────┐
│  Repository Katmanı (veri erişim) │
│  sqlc / pgx ile PostgreSQL        │
└───────────────┬───────────────────┘
                ↓
     PostgreSQL · Redis · MinIO · NATS (opsiyonel)
```

### ER Şeması — Ana Tablolar

```
users ─────────────┬──────────────── workspace_members
  │                │                        │
  │                └──── workspaces ────────┘
  │                         │
  │                         ├── tasks ─── task_labels ─── labels
  │                         │      │
  │                         │      ├── comments
  │                         │      └── attachments
  │                         │
  └── refresh_tokens        └── audit_logs
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

ER şeması olmadan migration yazarken:

- Foreign key sırası karışır (`tasks` tablosu `workspaces`'ten önce oluşturulamaz)
- `ON DELETE CASCADE` unutulur; silinen workspace'in task'ları yetim kalır
- RBAC kontrolü hangi tabloda yapılacak belirsizleşir (`workspace_members.role`)

Mimari diyagram ise **Redis nereye girer, SSE nasıl çalışır** gibi kararları netleştirir.

---

## 3. Nasıl Yapılır?

### Tablo tanımları

```sql
-- users
CREATE TABLE users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name        VARCHAR(100) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- workspaces
CREATE TABLE workspaces (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(100) NOT NULL,
    slug        VARCHAR(100) NOT NULL UNIQUE,
    owner_id    UUID NOT NULL REFERENCES users(id),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- workspace_members (RBAC burada)
CREATE TABLE workspace_members (
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role         VARCHAR(20) NOT NULL CHECK (role IN ('admin','member','viewer')),
    joined_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (workspace_id, user_id)
);

-- tasks
CREATE TABLE tasks (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    title        VARCHAR(200) NOT NULL,
    description  TEXT,
    status       VARCHAR(20) NOT NULL DEFAULT 'todo'
                 CHECK (status IN ('todo','doing','done')),
    assignee_id  UUID REFERENCES users(id) ON DELETE SET NULL,
    created_by   UUID NOT NULL REFERENCES users(id),
    position     INT NOT NULL DEFAULT 0,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- labels
CREATE TABLE labels (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name         VARCHAR(50) NOT NULL,
    color        VARCHAR(7) NOT NULL DEFAULT '#6B7280',
    UNIQUE (workspace_id, name)
);

-- task_labels (çoka-çok)
CREATE TABLE task_labels (
    task_id  UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    label_id UUID NOT NULL REFERENCES labels(id) ON DELETE CASCADE,
    PRIMARY KEY (task_id, label_id)
);

-- comments
CREATE TABLE comments (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id    UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    user_id    UUID NOT NULL REFERENCES users(id),
    body       TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- attachments
CREATE TABLE attachments (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id     UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    uploaded_by UUID NOT NULL REFERENCES users(id),
    file_name   VARCHAR(255) NOT NULL,
    file_key    VARCHAR(500) NOT NULL,  -- S3/MinIO key
    file_size   BIGINT NOT NULL,
    mime_type   VARCHAR(100) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- refresh_tokens
CREATE TABLE refresh_tokens (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- audit_logs
CREATE TABLE audit_logs (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID REFERENCES workspaces(id) ON DELETE SET NULL,
    user_id      UUID REFERENCES users(id) ON DELETE SET NULL,
    action       VARCHAR(50) NOT NULL,
    entity_type  VARCHAR(50) NOT NULL,
    entity_id    UUID,
    metadata     JSONB,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### İndeksler

```sql
CREATE INDEX idx_tasks_workspace_status ON tasks(workspace_id, status);
CREATE INDEX idx_tasks_assignee ON tasks(assignee_id);
CREATE INDEX idx_audit_workspace_created ON audit_logs(workspace_id, created_at DESC);
CREATE INDEX idx_comments_task ON comments(task_id, created_at);
```

### Durum makinesi (task status)

```
  todo ──→ doing ──→ done
   ↑                  ✗ (geri dönüş yok MVP'de)
   ✗ ← doing
```

Geçerli geçişler: `todo→doing`, `doing→done`, `doing→todo` (opsiyonel geri alma).

### `docs/architecture.md` oluştur

Proje kökünde mimari notlarını kaydet; 8.3'te bu yapıya uygun klasör açacaksın.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `taskflow/docs/er-schema.sql` dosyasına yukarıdaki SQL'i kaydet.
2. [dbdiagram.io](https://dbdiagram.io) veya draw.io ile ER diyagramını çiz.
3. Şu soruları cevapla ve `notlarim/8.2.md`'ye yaz:
   - Workspace silinince task'lar ne olur? (`ON DELETE CASCADE`)
   - `viewer` yetkisi hangi tabloda tutulur? (`workspace_members.role`)
   - SSE bildirimi hangi tabloya bağlı? (`tasks`, `comments` → event üretir)
4. Eksik tablo var mı kontrol et: `notifications` tablosu 8.13'te eklenecek.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `user_id` her yerde `NOT NULL` | `assignee_id` nullable olmalı |
| Rolü `users` tablosuna koymak | Rol workspace bazlı: `workspace_members` |
| UUID yerine auto-increment | Dağıtık sistemde UUID tercih et |
| `status` için ENUM tipi (erken) | MVP'de `CHECK` constraint yeterli |
| İndeks planlamayı unutmak | Sık sorgulanan kolonlara indeks ekle |

---

## 6. Mini Quiz

**S1:** `workspace_members` tablosunun composite primary key'i nedir?

**S2:** Workspace silindiğinde `tasks` ne olur?

**S3:** `assignee_id` neden nullable?

**S4:** Audit log'da `metadata JSONB` ne işe yarar?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `(workspace_id, user_id)` — bir kullanıcı aynı workspace'te tek kayıt.

**C2:** `ON DELETE CASCADE` ile tüm task'lar silinir.

**C3:** Görev oluşturulurken henüz atanmamış olabilir.

**C4:** Değişiklik detaylarını esnek JSON olarak saklar (eski/yeni değer).

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

1. `docs/er-schema.sql` — tam SQL şeması
2. `docs/architecture.md` — katmanlı mimari açıklaması + ASCII diyagram
3. dbdiagram.io'dan export edilmiş PNG veya PDF

Commit: `docs: add ER schema and architecture diagram (ders 8.2)`

---

## Sonraki Ders

→ [Ders 8.3 — Proje iskeleti oluşturma](08-03-proje-iskeleti-olusturma.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
