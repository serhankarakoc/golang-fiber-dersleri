# Ders 6.6 — Integration Test — testcontainers + PostgreSQL

🟡 **Seviye:** Orta–İleri  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 6.5, Docker kurulu

---

## 1. Bu Nedir?

**Integration test**, birden fazla bileşenin birlikte çalışmasını doğrular. Bu derste gerçek PostgreSQL container'ı ile repository katmanını test ediyoruz.

**testcontainers-go**, test sırasında Docker container başlatır, test bitince temizler:

```
go test başlar
    → PostgreSQL container ayağa kalkar
    → Migration çalışır
    → Gerçek SQL sorguları test edilir
    → Container silinir
go test biter
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Mock repository iş kuralını test eder; **gerçek SQL, constraint, transaction** davranışını test etmez:

- `UNIQUE` constraint ihlali
- Foreign key cascade
- `SERIALIZABLE` isolation
- Migration uyumsuzluğu

testcontainers, CI'da da lokaldeki gibi gerçek DB ile test imkânı verir.

---

## 3. Nasıl Yapılır?

### Bağımlılık

```powershell
go get github.com/testcontainers/testcontainers-go
go get github.com/testcontainers/testcontainers-go/modules/postgres
```

### Test helper — container setup

```go
// internal/repository/postgres_test.go
//go:build integration

package repository_test

import (
    "context"
    "database/sql"
    "fmt"
    "testing"
    "time"

    "github.com/testcontainers/testcontainers-go"
    "github.com/testcontainers/testcontainers-go/modules/postgres"
    "github.com/testcontainers/testcontainers-go/wait"
    _ "github.com/jackc/pgx/v5/stdlib"
)

func setupPostgres(t *testing.T) (*sql.DB, func()) {
    t.Helper()
    ctx := context.Background()

    pgContainer, err := postgres.Run(ctx,
        "postgres:16-alpine",
        postgres.WithDatabase("testdb"),
        postgres.WithUsername("test"),
        postgres.WithPassword("test"),
        testcontainers.WithWaitStrategy(
            wait.ForLog("database system is ready to accept connections").
                WithOccurrence(2).
                WithStartupTimeout(60*time.Second),
        ),
    )
    if err != nil {
        t.Fatalf("container başlatılamadı: %v", err)
    }

    connStr, err := pgContainer.ConnectionString(ctx, "sslmode=disable")
    if err != nil {
        t.Fatal(err)
    }

    db, err := sql.Open("pgx", connStr)
    if err != nil {
        t.Fatal(err)
    }

    // Migration
    _, err = db.Exec(`
        CREATE TABLE users (
            id BIGSERIAL PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
    `)
    if err != nil {
        t.Fatal(err)
    }

    cleanup := func() {
        db.Close()
        if err := pgContainer.Terminate(ctx); err != nil {
            t.Logf("container terminate: %v", err)
        }
    }
    return db, cleanup
}
```

### Integration test

```go
func TestPostgresUserRepo_CreateAndFind(t *testing.T) {
    if testing.Short() {
        t.Skip("integration test; -short ile atlanır")
    }

    db, cleanup := setupPostgres(t)
    defer cleanup()

    repo := repository.NewPostgresUserRepo(db)
    ctx := context.Background()

    user := &domain.User{Email: "integration@test.com", Name: "Test User"}
    if err := repo.Create(ctx, user); err != nil {
        t.Fatal(err)
    }

    found, err := repo.FindByEmail(ctx, "integration@test.com")
    if err != nil {
        t.Fatal(err)
    }
    if found.Name != "Test User" {
        t.Fatalf("name: %s", found.Name)
    }
}

func TestPostgresUserRepo_DuplicateEmail(t *testing.T) {
    if testing.Short() {
        t.Skip("integration test")
    }

    db, cleanup := setupPostgres(t)
    defer cleanup()

    repo := repository.NewPostgresUserRepo(db)
    ctx := context.Background()

    _ = repo.Create(ctx, &domain.User{Email: "dup@test.com", Name: "A"})
    err := repo.Create(ctx, &domain.User{Email: "dup@test.com", Name: "B"})
    if err == nil {
        t.Fatal("unique constraint ihlali bekleniyordu")
    }
}
```

### Build tag ile ayırma

```powershell
# Sadece birim testleri (hızlı)
go test ./... -short

# Integration dahil (Docker gerekli)
go test ./... -tags=integration
```

`.github/workflows/ci.yml` içinde integration job ayrı tutulur (Ders 6.15).
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-6-6 -Force
cd alistirmalar/ders-6-6
go mod init ders-6-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **testcontainers + PostgreSQL** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Container cleanup unutmak | `defer cleanup()` veya `t.Cleanup` |
| CI'da Docker yok | Docker-in-Docker veya ayrı job |
| Her test yeni container | Paylaşımlı container + transaction rollback |
| Migration prod'dan farklı | Aynı migration dosyalarını kullan |
| Timeout çok kısa | `startupTimeout: 60s` |

---

## 6. Mini Quiz

**S1:** Integration test birim testten nasıl ayrılır?  
**S2:** `testing.Short()` ne işe yarar?  
**S3:** testcontainers neden tercih edilir?  
**S4:** Build tag (`//go:build integration`) avantajı nedir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Gerçek dış bağımlılık (DB, Redis) kullanır; birim test mock kullanır.  
**C2:** `go test -short` ile yavaş testleri atlamak için flag.  
**C3:** Her geliştiricide/CI'da izole, gerçek servis; manuel DB kurulumu gerekmez.  
**C4:** Integration testleri varsayılan build'den hariç tutar; hızlı feedback döngüsü.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** Redis testcontainers ile cache repository integration testi yaz. SET/GET/TTL senaryoları. Makefile: `test-integration` hedefi.

---

## Sonraki Ders

→ [Ders 6.7 — HTTP test — `httptest` + Fiber](06-07-http-test-httptest-fiber.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
