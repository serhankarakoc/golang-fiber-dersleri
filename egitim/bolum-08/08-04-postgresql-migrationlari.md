# Ders 8.4 — PostgreSQL Migration'ları

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.3

---

## 1. Bu Nedir?

**Migration**, veritabanı şemasının versiyonlanmış değişiklik dosyalarıdır. Her migration `up` (uygula) ve `down` (geri al) içerir.

TaskFlow'da `golang-migrate` kullanıyoruz:

```
migrations/
├── 000001_init_schema.up.sql
├── 000001_init_schema.down.sql
├── 000002_add_notifications.up.sql
└── 000002_add_notifications.down.sql
```

Migration akışı:

```
Boş DB → up 000001 → tablolar oluşur → up 000002 → yeni tablo → ...
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- **Tekrarlanabilirlik:** Her geliştirici ve CI aynı şemayı alır
- **Geri alma:** Hatalı migration `down` ile geri çevrilir
- **Üretim güvenliği:** Manuel SQL yerine otomatik, loglanan süreç
- **Takım uyumu:** "Bende çalışıyor" şema farkından kaynaklanmaz

---

## 3. Nasıl Yapılır?

### Adım 1 — PostgreSQL başlat (Docker)

```powershell
docker run -d --name taskflow-pg `
  -e POSTGRES_USER=taskflow `
  -e POSTGRES_PASSWORD=taskflow `
  -e POSTGRES_DB=taskflow `
  -p 5432:5432 postgres:16-alpine
```

### Adım 2 — `000001_init_schema.up.sql`

8.2'deki ER şemasının tamamını bu dosyaya koy. Başına:

```sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- gen_random_uuid() için

-- users tablosu
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name          VARCHAR(100) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ... (8.2'deki tüm tablolar)
```

### Adım 3 — `000001_init_schema.down.sql`

```sql
DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS refresh_tokens;
DROP TABLE IF EXISTS attachments;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS task_labels;
DROP TABLE IF EXISTS labels;
DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS workspace_members;
DROP TABLE IF EXISTS workspaces;
DROP TABLE IF EXISTS users;
```

Sıra önemli: child tablolar önce silinir.

### Adım 4 — Migrate CLI kur

```powershell
go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
```

### Adım 5 — Migration çalıştır

```powershell
migrate -path migrations -database "postgres://taskflow:taskflow@localhost:5432/taskflow?sslmode=disable" up
```

### Adım 6 — Go'dan migration (opsiyonel, CI için)

`internal/database/migrate.go`:

```go
package database

import (
    "fmt"

    "github.com/golang-migrate/migrate/v4"
    _ "github.com/golang-migrate/migrate/v4/database/postgres"
    _ "github.com/golang-migrate/migrate/v4/source/file"
)

func RunMigrations(databaseURL string) error {
    m, err := migrate.New("file://migrations", databaseURL)
    if err != nil {
        return fmt.Errorf("migrate new: %w", err)
    }
    defer m.Close()

    if err := m.Up(); err != nil && err != migrate.ErrNoChange {
        return fmt.Errorf("migrate up: %w", err)
    }
    return nil
}
```

`main.go`'da başlangıçta çağır:

```go
if err := database.RunMigrations(cfg.DatabaseURL); err != nil {
    log.Fatal("migration:", err)
}
```

### Adım 7 — `internal/database/pool.go`

```go
package database

import (
    "context"

    "github.com/jackc/pgx/v5/pgxpool"
)

func NewPool(ctx context.Context, databaseURL string) (*pgxpool.Pool, error) {
    return pgxpool.New(ctx, databaseURL)
}
```

### Makefile hedefi

```makefile
migrate-up:
	migrate -path migrations -database "$(DATABASE_URL)" up

migrate-down:
	migrate -path migrations -database "$(DATABASE_URL)" down 1

migrate-create:
	migrate create -ext sql -dir migrations -seq $(NAME)
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `migrate up` çalıştır; `\dt` ile psql'de tabloları listele.
2. `migrate down 1` ile geri al; tabloların silindiğini doğrula.
3. Tekrar `up` — temiz kurulum simülasyonu.
4. Bilerek hatalı SQL ekle (syntax error); migrate'in durduğunu gör.
5. `schema_migrations` tablosunda versiyon numarasını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Production'da `down` çalıştırmak | Prod'da sadece `up`; veri kaybı riski |
| Migration dosyasını düzenlemek (uygulandıktan sonra) | Yeni migration oluştur, eskisini değiştirme |
| `gen_random_uuid()` extension olmadan | `CREATE EXTENSION pgcrypto` ekle |
| Foreign key sırası yanlış | Parent tablolar önce oluşturulmalı |
| `migrate` path Windows'ta | `file://migrations` forward slash kullan |

---

## 6. Mini Quiz

**S1:** Uygulanmış migration dosyası neden düzenlenmez?

**S2:** `down` migration'da tablo silme sırası neden önemli?

**S3:** `migrate.ErrNoChange` ne anlama gelir?

**S4:** `schema_migrations` tablosu ne tutar?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Farklı ortamlarda şema tutarsızlığı oluşur; checksum uyuşmazlığı.

**C2:** Child tablolar parent'a bağlı; önce child silinmeli.

**C3:** Tüm migration'lar zaten uygulanmış; hata değil.

**C4:** Hangi migration versiyonunun uygulandığını (dirty flag dahil).

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

1. `000001_init_schema` up/down dosyalarını tamamla (8.2 şeması)
2. `make migrate-up` çalışsın
3. `main.go` başlangıcında otomatik migration
4. README'ye migration komutlarını ekle

Commit: `feat: add initial database migrations (ders 8.4)`

---

## Sonraki Ders

→ [Ders 8.5 — Config ve environment yönetimi](08-05-config-ve-environment-yonetimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
