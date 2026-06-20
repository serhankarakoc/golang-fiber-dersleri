# Ders 4.1.1 — Katmanlı mimari: handler → service → repository → DB

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** Bölüm 2–3 Fiber temelleri

---

## 1. Bu Nedir?

**Katmanlı mimari**, bir web API'sini sorumluluklara göre katmanlara ayırma yöntemidir.

**Benzetme — Restoran:**
- **Handler (garson):** Müşteriden siparişi alır, mutfağa iletir, tabağı getirir.
- **Service (şef):** Tarifi uygular, kuralları kontrol eder ("bu masa vegan mı?").
- **Repository (depo sorumlusu):** Malzemeyi depodan getirir, geri koyar.
- **DB (depo):** Verinin kalıcı saklandığı yer.

```
HTTP İsteği → Handler → Service → Repository → PostgreSQL
                ↑          ↑           ↑
           JSON/HTTP   İş kuralları   SQL sorguları
```

TaskFlow projesinde her katman tek bir iş yapar; böylece test, bakım ve ekip çalışması kolaylaşır.

---

## 2. Neden Lazım?

Tüm kodu `main.go` içine yazarsan ilk gün hızlı başlarsın ama üçüncü haftada her değişiklik bir domino etkisi yaratır.

Katmanlı mimari şunları sağlar:
- Handler'da HTTP detayı, service'te iş kuralı, repository'de SQL ayrılır.
- Service katmanı mock repository ile unit test edilebilir.
- Yarın veritabanını PostgreSQL'den başka bir şeye taşısan handler değişmez.

Gerçek senaryo: "Görev oluştur" isteği geldiğinde handler JSON parse eder, service "başlık boş mu?" kontrol eder, repository `INSERT` çalıştırır.

---

## 3. Nasıl Yapılır?

### TaskFlow katman yapısı

```
taskflow/
├── internal/handler/task_handler.go   # HTTP
├── internal/service/task_service.go # İş kuralları
└── internal/repository/task_repo.go # SQL
```

### Handler — sadece HTTP

```go
// internal/handler/task_handler.go
package handler

import (
    "github.com/gofiber/fiber/v3"
    "taskflow/internal/service"
)

type TaskHandler struct {
    svc *service.TaskService
}

func (h *TaskHandler) Create(c fiber.Ctx) error {
    var req struct {
        Title string `json:"title"`
    }
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    task, err := h.svc.Create(c.Context(), req.Title)
    if err != nil {
        return err // ErrorHandler yakalar
    }
    return c.Status(fiber.StatusCreated).JSON(task)
}
```

### Service — iş kuralları

```go
// internal/service/task_service.go
package service

import (
    "context"
    "errors"
    "taskflow/internal/repository"
)

type TaskService struct {
    repo repository.TaskRepository
}

func (s *TaskService) Create(ctx context.Context, title string) (*repository.Task, error) {
    if title == "" {
        return nil, errors.New("başlık boş olamaz")
    }
    return s.repo.Insert(ctx, title)
}
```

### Repository — SQL

```go
// internal/repository/task_repo.go
package repository

import (
    "context"
    "github.com/jackc/pgx/v5/pgxpool"
)

type Task struct {
    ID    int64  `json:"id"`
    Title string `json:"title"`
}

type TaskRepository interface {
    Insert(ctx context.Context, title string) (*Task, error)
}

type PostgresTaskRepo struct {
    pool *pgxpool.Pool
}

func (r *PostgresTaskRepo) Insert(ctx context.Context, title string) (*Task, error) {
    var t Task
    err := r.pool.QueryRow(ctx,
        `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title`,
        title,
    ).Scan(&t.ID, &t.Title)
    return &t, err
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `taskflow` klasörü aç, üç katmanı yukarıdaki gibi oluştur.
2. Handler'da `Create` metodunu route'a bağla:

```go
h := handler.NewTaskHandler(svc)
app.Post("/v1/tasks", h.Create)
```

3. `curl` ile test et:

```bash
curl -X POST http://localhost:3000/v1/tasks   -H "Content-Type: application/json"   -d '{"title":"Fiber öğren"}'
```

4. Bilerek service'e boş başlık gönder; 500 yerine anlamlı hata döndüğünü doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| SQL sorgusunu handler'da yazmak | SQL yalnızca repository katmanında olmalı |
| Service'in `fiber.Ctx` kullanması | Service HTTP'den bağımsız; `context.Context` kullan |
| Repository'de iş kuralı kontrolü | Boş başlık gibi kurallar service'te |
| Katmanları atlayarak doğrudan DB çağırmak | Handler → Service → Repository zincirini koru |

---

## 6. Mini Quiz

**S1:** Handler katmanının tek görevi nedir?

**S2:** Service katmanı neden repository arayüzüne bağımlı?

**S3:** Repository pattern'in faydası nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** HTTP isteğini almak, parse etmek ve HTTP yanıtı döndürmek
**C2:** Testte mock kullanabilmek ve DB detayından izole kalmak için
**C3:** Veri erişim kodunu tek yerde toplar; SQL değişince handler/service etkilenmez

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

TaskFlow için `User` kaynağı ekle: `UserHandler`, `UserService`, `UserRepository` üçlüsünü yaz. `GET /v1/users/:id` endpoint'i çalışsın; repository mock ile service unit testi ekle.

---

## Sonraki Ders

→ [Ders 4.1.2 — Standard Go Project Layout](01-02-standard-go-project-layout.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
