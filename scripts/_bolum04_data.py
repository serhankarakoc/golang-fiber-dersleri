# -*- coding: utf-8 -*-
"""Bölüm 4 ders verisi — 57 ders."""
from __future__ import annotations

LESSONS: list[dict] = []

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.1 — Proje Mimarisi
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='01-01-katmanli-mimari-handler-service-repository-db.md',
    num='4.1.1',
    title='Katmanlı mimari: handler → service → repository → DB',
    level='🟡',
    sure='35 dk',
    prereq='Bölüm 2–3 Fiber temelleri',
    nedir='**Katmanlı mimari**, bir web API\'sini sorumluluklara göre katmanlara ayırma yöntemidir.\n\n**Benzetme — Restoran:**\n- **Handler (garson):** Müşteriden siparişi alır, mutfağa iletir, tabağı getirir.\n- **Service (şef):** Tarifi uygular, kuralları kontrol eder ("bu masa vegan mı?").\n- **Repository (depo sorumlusu):** Malzemeyi depodan getirir, geri koyar.\n- **DB (depo):** Verinin kalıcı saklandığı yer.\n\n```\nHTTP İsteği → Handler → Service → Repository → PostgreSQL\n                ↑          ↑           ↑\n           JSON/HTTP   İş kuralları   SQL sorguları\n```\n\nTaskFlow projesinde her katman tek bir iş yapar; böylece test, bakım ve ekip çalışması kolaylaşır.',
    neden='Tüm kodu `main.go` içine yazarsan ilk gün hızlı başlarsın ama üçüncü haftada her değişiklik bir domino etkisi yaratır.\n\nKatmanlı mimari şunları sağlar:\n- Handler\'da HTTP detayı, service\'te iş kuralı, repository\'de SQL ayrılır.\n- Service katmanı mock repository ile unit test edilebilir.\n- Yarın veritabanını PostgreSQL\'den başka bir şeye taşısan handler değişmez.\n\nGerçek senaryo: "Görev oluştur" isteği geldiğinde handler JSON parse eder, service "başlık boş mu?" kontrol eder, repository `INSERT` çalıştırır.',
    nasil='### TaskFlow katman yapısı\n\n```\ntaskflow/\n├── internal/handler/task_handler.go   # HTTP\n├── internal/service/task_service.go # İş kuralları\n└── internal/repository/task_repo.go # SQL\n```\n\n### Handler — sadece HTTP\n\n```go\n// internal/handler/task_handler.go\npackage handler\n\nimport (\n    "github.com/gofiber/fiber/v3"\n    "taskflow/internal/service"\n)\n\ntype TaskHandler struct {\n    svc *service.TaskService\n}\n\nfunc (h *TaskHandler) Create(c fiber.Ctx) error {\n    var req struct {\n        Title string `json:"title"`\n    }\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    task, err := h.svc.Create(c.Context(), req.Title)\n    if err != nil {\n        return err // ErrorHandler yakalar\n    }\n    return c.Status(fiber.StatusCreated).JSON(task)\n}\n```\n\n### Service — iş kuralları\n\n```go\n// internal/service/task_service.go\npackage service\n\nimport (\n    "context"\n    "errors"\n    "taskflow/internal/repository"\n)\n\ntype TaskService struct {\n    repo repository.TaskRepository\n}\n\nfunc (s *TaskService) Create(ctx context.Context, title string) (*repository.Task, error) {\n    if title == "" {\n        return nil, errors.New("başlık boş olamaz")\n    }\n    return s.repo.Insert(ctx, title)\n}\n```\n\n### Repository — SQL\n\n```go\n// internal/repository/task_repo.go\npackage repository\n\nimport (\n    "context"\n    "github.com/jackc/pgx/v5/pgxpool"\n)\n\ntype Task struct {\n    ID    int64  `json:"id"`\n    Title string `json:"title"`\n}\n\ntype TaskRepository interface {\n    Insert(ctx context.Context, title string) (*Task, error)\n}\n\ntype PostgresTaskRepo struct {\n    pool *pgxpool.Pool\n}\n\nfunc (r *PostgresTaskRepo) Insert(ctx context.Context, title string) (*Task, error) {\n    var t Task\n    err := r.pool.QueryRow(ctx,\n        `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title`,\n        title,\n    ).Scan(&t.ID, &t.Title)\n    return &t, err\n}\n```',
    dene='1. `taskflow` klasörü aç, üç katmanı yukarıdaki gibi oluştur.\n2. Handler\'da `Create` metodunu route\'a bağla:\n\n```go\nh := handler.NewTaskHandler(svc)\napp.Post("/v1/tasks", h.Create)\n```\n\n3. `curl` ile test et:\n\n```bash\ncurl -X POST http://localhost:3000/v1/tasks   -H "Content-Type: application/json"   -d \'{"title":"Fiber öğren"}\'\n```\n\n4. Bilerek service\'e boş başlık gönder; 500 yerine anlamlı hata döndüğünü doğrula.',
    hatalar=[
        ("SQL sorgusunu handler'da yazmak", 'SQL yalnızca repository katmanında olmalı'),
        ("Service'in `fiber.Ctx` kullanması", "Service HTTP'den bağımsız; `context.Context` kullan"),
        ("Repository'de iş kuralı kontrolü", "Boş başlık gibi kurallar service'te"),
        ('Katmanları atlayarak doğrudan DB çağırmak', 'Handler → Service → Repository zincirini koru'),
    ],
    quiz=[
        ('Handler katmanının tek görevi nedir?', 'HTTP isteğini almak, parse etmek ve HTTP yanıtı döndürmek'),
        ('Service katmanı neden repository arayüzüne bağımlı?', 'Testte mock kullanabilmek ve DB detayından izole kalmak için'),
        ("Repository pattern'in faydası nedir?", 'Veri erişim kodunu tek yerde toplar; SQL değişince handler/service etkilenmez'),
    ],
    odev="TaskFlow için `User` kaynağı ekle: `UserHandler`, `UserService`, `UserRepository` üçlüsünü yaz. `GET /v1/users/:id` endpoint'i çalışsın; repository mock ile service unit testi ekle.",
    next_link='01-02-standard-go-project-layout.md',
    next_title='Ders 4.1.2 — Standard Go Project Layout',
))

LESSONS.append(dict(
    file='01-02-standard-go-project-layout.md',
    num='4.1.2',
    title='Standard Go Project Layout',
    level='🟡',
    sure='30 dk',
    prereq='4.1.1',
    nedir='[Standard Go Project Layout](https://github.com/golang-standards/project-layout), Go projelerinde klasör yapısı için yaygın kabul görmüş bir rehberdir.\n\n**Önemli not:** Bu bir resmi Go standardı değil; topluluk konsensüsüdür. Küçük projelerde her klasör gerekmez.\n\n```\ntaskflow/\n├── cmd/\n│   └── api/main.go          # Çalıştırılabilir giriş noktası\n├── internal/                # Dışarıdan import edilemez\n│   ├── config/\n│   ├── handler/\n│   ├── service/\n│   └── repository/\n├── pkg/                     # Dış projeler import edebilir\n│   └── response/\n├── migrations/              # SQL migration dosyaları\n├── docker-compose.yml\n├── Makefile\n├── go.mod\n└── .env.example\n```\n\n`internal/` paketi Go derleyicisi tarafından dışarıdan import edilemez — bu bir dil özelliğidir.',
    neden='Tutarlı klasör yapısı olmadan:\n- Yeni geliştirici "config nerede?" diye 20 dakika kaybeder.\n- `main.go` 800 satıra şişer.\n- Test dosyaları dağınık kalır.\n\nTaskFlow gibi büyüyen bir API\'de `cmd/`, `internal/`, `migrations/` ayrımı CI/CD ve Docker build süreçlerini de kolaylaştırır.',
    nasil='### Klasörleri oluştur\n\n```bash\nmkdir -p cmd/api internal/{config,handler,service,repository,middleware}          pkg/response migrations\ngo mod init github.com/you/taskflow\n```\n\n### go.mod\n\n```go\nmodule github.com/you/taskflow\n\ngo 1.23\n\nrequire (\n    github.com/gofiber/fiber/v3 v3.0.0\n    github.com/jackc/pgx/v5 v5.7.0\n    github.com/redis/go-redis/v9 v9.7.0\n)\n```\n\n### docker-compose.yml (PostgreSQL + Redis)\n\n```yaml\nservices:\n  postgres:\n    image: postgres:16-alpine\n    environment:\n      POSTGRES_USER: taskflow\n      POSTGRES_PASSWORD: secret\n      POSTGRES_DB: taskflow\n    ports:\n      - "5432:5432"\n    volumes:\n      - pgdata:/var/lib/postgresql/data\n\n  redis:\n    image: redis:7-alpine\n    ports:\n      - "6379:6379"\n\nvolumes:\n  pgdata:\n```\n\n### .env.example\n\n```env\nAPP_PORT=3000\nDATABASE_URL=postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable\nREDIS_URL=redis://localhost:6379/0\nJWT_SECRET=degistir-bunu-32-karakter-minimum\n```',
    dene='1. Yukarıdaki klasör yapısını oluştur.\n2. `docker compose up -d` ile PostgreSQL ve Redis\'i başlat.\n3. `psql` veya `docker exec` ile bağlantıyı doğrula:\n\n```bash\ndocker compose exec postgres psql -U taskflow -c "SELECT 1"\ndocker compose exec redis redis-cli ping\n```\n\n4. `tree` veya `dir /s` ile yapının doğru olduğunu kontrol et.',
    hatalar=[
        ('Her şeyi kök dizine koymak', '`cmd/`, `internal/`, `pkg/` ayrımını kullan'),
        ('`internal/` paketini dışarı export etmeye çalışmak', 'Paylaşılacak kod `pkg/` altına'),
        ("`.env` dosyasını git'e commit etmek", 'Sadece `.env.example` commit et'),
        ("Layout'u küçük script için aşırı kullanmak", 'Tek dosyalık araçta layout gerekmez'),
    ],
    quiz=[
        ('`internal/` paketinin özelliği nedir?', 'Go derleyicisi dış modüllerin import etmesini engeller'),
        ('`cmd/api/` ne içerir?', 'Çalıştırılabilir uygulamanın `main` fonksiyonu'),
        ('`migrations/` klasörü ne için?', 'Veritabanı şema değişiklik SQL dosyaları'),
    ],
    odev="TaskFlow layout'unu oluştur; `README.md` içine klasör ağacını ve her klasörün sorumluluğunu 1 cümleyle açıkla.",
    next_link='01-03-cmd-api-main-go-giris-noktasi.md',
    next_title='Ders 4.1.3 — cmd/api/main.go',
))

LESSONS.append(dict(
    file='01-03-cmd-api-main-go-giris-noktasi.md',
    num='4.1.3',
    title='cmd/api/main.go — giriş noktası',
    level='🟡',
    sure='35 dk',
    prereq='4.1.2',
    nedir="`cmd/api/main.go`, TaskFlow uygulamasının **giriş noktasıdır** — program buradan başlar.\n\n**Benzetme:** Bir fabrikanın ana güç düğmesi. Düğmeye basınca config yüklenir, veritabanı bağlanır, route'lar kayıt edilir, sunucu dinlemeye başlar.\n\n`main` paketinin görevi **orkestrasyon**dur: bileşenleri bir araya getirir, kendisi iş kuralı içermez.",
    neden="`main.go` şişerse:\n- Test edilemez (main paketi test edilemez kolayca).\n- Graceful shutdown, signal handling dağınık kalır.\n- Birden fazla binary (api, worker, migrate) tek dosyada karışır.\n\n`cmd/api/` ve `cmd/worker/` gibi ayrı giriş noktaları monorepo'da yaygındır.",
    nasil='```go\n// cmd/api/main.go\npackage main\n\nimport (\n    "context"\n    "log"\n    "os"\n    "os/signal"\n    "syscall"\n    "time"\n\n    "github.com/gofiber/fiber/v3"\n    "github.com/jackc/pgx/v5/pgxpool"\n    "github.com/you/taskflow/internal/config"\n    "github.com/you/taskflow/internal/handler"\n    "github.com/you/taskflow/internal/repository"\n    "github.com/you/taskflow/internal/service"\n)\n\nfunc main() {\n    cfg, err := config.Load()\n    if err != nil {\n        log.Fatal("config:", err)\n    }\n\n    ctx := context.Background()\n    pool, err := pgxpool.New(ctx, cfg.DatabaseURL)\n    if err != nil {\n        log.Fatal("db:", err)\n    }\n    defer pool.Close()\n\n    taskRepo := repository.NewPostgresTaskRepo(pool)\n    taskSvc := service.NewTaskService(taskRepo)\n    taskH := handler.NewTaskHandler(taskSvc)\n\n    app := fiber.New(fiber.Config{\n        AppName: "TaskFlow API",\n    })\n\n    v1 := app.Group("/v1")\n    v1.Get("/health", func(c fiber.Ctx) error {\n        return c.JSON(fiber.Map{"status": "ok"})\n    })\n    v1.Post("/tasks", taskH.Create)\n    v1.Get("/tasks/:id", taskH.GetByID)\n\n    // Graceful shutdown\n    quit := make(chan os.Signal, 1)\n    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)\n\n    go func() {\n        log.Printf("TaskFlow :%s dinleniyor", cfg.Port)\n        if err := app.Listen(":" + cfg.Port); err != nil {\n            log.Fatal(err)\n        }\n    }()\n\n    <-quit\n    log.Println("kapanıyor...")\n    shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)\n    defer cancel()\n    _ = app.ShutdownWithContext(shutdownCtx)\n}\n```\n\n**Kural:** `main.go` içinde SQL veya karmaşık iş kuralı yazma — sadece wiring.',
    dene='1. `main.go`\'yu yaz ve çalıştır: `go run ./cmd/api`\n2. Health check:\n\n```bash\ncurl http://localhost:3000/v1/health\n```\n\n3. `Ctrl+C` ile kapat; "kapanıyor..." logunu gör.\n4. Bilerek yanlış `DATABASE_URL` ver; başlangıçta anlamlı hata mesajı al.',
    hatalar=[
        ("main.go'da 500+ satır kod", 'Wiring dışındaki her şeyi internal/ altına taşı'),
        ('Signal handling olmadan deploy', "SIGTERM'de graceful shutdown ekle"),
        ('Hata durumunda `log.Println` ile devam', 'Kritik hatalarda `log.Fatal` veya return'),
        ('Context olmadan DB bağlantısı', '`context.Background()` veya signal ctx kullan'),
    ],
    quiz=[
        ('main paketinin rolü nedir?', 'Bileşenleri birleştirip uygulamayı başlatmak'),
        ('Graceful shutdown neden önemli?', 'Aktif isteklerin tamamlanmasına izin verir; veri kaybını önler'),
        ("Route tanımları main'de mi kalmalı?", 'Mümkünse `internal/handler` veya `internal/router` paketine taşı'),
    ],
    odev='`internal/router/router.go` oluştur; `main.go` sadece `router.Setup(app, deps)` çağırsın. main.go 50 satırın altında kalsın.',
    next_link='01-04-internal-disa-kapali-paketler.md',
    next_title='Ders 4.1.4 — internal/',
))

LESSONS.append(dict(
    file='01-04-internal-disa-kapali-paketler.md',
    num='4.1.4',
    title='internal/ — dışa kapalı paketler',
    level='🟡',
    sure='25 dk',
    prereq='4.1.3',
    nedir="Go'da `internal/` klasörü, **yalnızca aynı modül ağacı içinden** import edilebilen paketler barındırır.\n\n**Benzetme:** Şirket içi telefon rehberi — dışarıdan arayan numarayı bulamaz.\n\n```\ntaskflow/internal/handler/  → sadece taskflow modülü import eder\ntaskflow/pkg/response/      → dış projeler de import edebilir\n```\n\nGo derleyicisi `internal` segmentini görünce import yolunu kısıtlar; bu bir **dil kuralıdır**.",
    neden="TaskFlow'un handler ve repository kodunu dışarı açarsan API sözleşmesi olmadan başka projeler bağımlı olur. `internal/` ile uygulama çekirdeğini korursun; paylaşılacak minimum kod `pkg/` altında kalır.",
    nasil='```go\n// internal/service/task_service.go\npackage service\n\nimport "github.com/you/taskflow/internal/repository"\n\ntype TaskService struct { repo repository.TaskRepository }\n\nfunc NewTaskService(r repository.TaskRepository) *TaskService {\n    return &TaskService{repo: r}\n}\n```\n\nDış modülden import **derleme hatası** verir:\n```go\nimport "github.com/you/taskflow/internal/service" // not allowed\n```\n\nPaylaşılacak kod `pkg/response` altında:\n```go\npackage response\n\ntype Envelope struct {\n    Success bool        `json:"success"`\n    Data    interface{} `json:"data,omitempty"`\n}\n```',
    dene='1. `internal/handler` oluştur; `go build ./...` çalıştır.\n2. Dış modülden `internal/` import etmeyi dene; hatayı oku.\n3. Ortak JSON tipini `pkg/response` altına taşı.',
    hatalar=[
        ('Tüm kodu pkg/ altına koymak', 'Uygulama çekirdeği internal/, paylaşılan API pkg/'),
        ('internal/ ismini yanlış yerde kullanmak', 'Yol .../internal/... şeklinde olmalı'),
        ("internal'da gereksiz export", 'Export edilen fonksiyonları bilinçli seç'),
        ("Testlerin internal'a erişemeyeceğini sanmak", 'Aynı modül içi testler erişir'),
    ],
    quiz=[
        ('internal/ paketini kim import edebilir?', 'Yalnızca aynı modül ağacındaki paketler'),
        ('pkg/ ile internal/ farkı?', 'pkg dışa açık; internal modül içine kapalı'),
        ('Bu kuralı kim uygular?', 'Go derleyicisi build zamanında'),
    ],
    odev="TaskFlow'da `internal/auth` oluştur; JWT doğrulama burada kalsın. README'de hangi paketin neden dışarı açık olduğunu açıkla.",
    next_link='01-05-pkg-paylasilabilir-paketler.md',
    next_title='Ders 4.1.5 — pkg/',
))

LESSONS.append(dict(
    file='01-05-pkg-paylasilabilir-paketler.md',
    num='4.1.5',
    title='pkg/ — paylaşılabilir paketler',
    level='🟡',
    sure='25 dk',
    prereq='4.1.4',
    nedir='`pkg/` klasörü **başka projelerin import edebileceği** stabil Go paketlerini barındırır.\n\nTaskFlow örneği: `pkg/response` (API zarfı), `pkg/pagination` (sayfalama meta).\n\n**Kural:** pkg altındaki her export bir kütüphane sözleşmesidir.',
    neden="Gerçekten tekrar kullanılan, HTTP'den bağımsız yardımcılar pkg'de olmalı — TaskFlow CLI aracı da aynı pagination struct'ını kullanabilir. Handler'a özel kod pkg'e taşınmamalı.",
    nasil='```go\n// pkg/response/envelope.go\npackage response\n\ntype Envelope struct {\n    Success bool        `json:"success"`\n    Data    interface{} `json:"data,omitempty"`\n    Error   *ErrorBody  `json:"error,omitempty"`\n}\n\nfunc OK(data interface{}) Envelope {\n    return Envelope{Success: true, Data: data}\n}\n```\n\nHandler kullanımı:\n```go\nfunc (h *TaskHandler) GetByID(c fiber.Ctx) error {\n    task, err := h.svc.GetByID(c.Context(), id)\n    if err != nil {\n        return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")\n    }\n    return c.JSON(response.OK(task))\n}\n```',
    dene="1. `pkg/response` ve `pkg/pagination` oluştur.\n2. Task list endpoint'inde `response.OK` + Meta döndür.\n3. `go doc github.com/you/taskflow/pkg/response` ile dokümantasyonu kontrol et.",
    hatalar=[
        ("İş kuralını pkg'e koymak", 'Service katmanında kalmalı'),
        ("pkg'de Fiber bağımlılığı", "Mümkünse stdlib; HTTP tipi handler'da"),
        ('Her helper için pkg açmak', 'Gerçekten paylaşılacaksa kullan'),
        ("Breaking change'i semver'siz yapmak", "Dışarı açık API'de uyumluluk koru"),
    ],
    quiz=[
        ('pkg/ ne zaman kullanılır?', 'Başka modüllerin import etmesi gereken stabil kod için'),
        ('response.Envelope neden handler dışında?', 'CLI ve worker da aynı formatı kullanabilir'),
        ("pkg'de Fiber import etmek neden kötü?", 'Bağımlılığı gereksiz yere yayar'),
    ],
    odev='`pkg/httperr` oluştur: HTTP status + business code eşlemesi. ErrorHandler bu paketi kullansın.',
    next_link='01-06-konfigurasyon-env-env-config-struct-validation.md',
    next_title='Ders 4.1.6 — Konfigürasyon',
))

LESSONS.append(dict(
    file='01-06-konfigurasyon-env-env-config-struct-validation.md',
    num='4.1.6',
    title='Konfigürasyon: env, .env, config struct, validation',
    level='🟡',
    sure='30 dk',
    prereq='4.1.5',
    nedir="Konfigürasyon, uygulamanın **ortam değişkenlerinden** okunan ayarlarıdır: port, DB URL, JWT secret.\n\n**Benzetme:** Arabanın gösterge paneli — motor (kod) aynı, ayarlar (env) ortama göre değişir.\n\nTaskFlow `Config` struct'ı tüm ayarları tek yerde toplar ve başlangıçta doğrular.",
    neden="Secret'ları koda gömersen git geçmişinde kalır. Her ortamda (dev/staging/prod) farklı değer gerekir. Config struct ile eksik değişkeni uygulama başlamadan yakalarsın.",
    nasil='```go\n// internal/config/config.go\npackage config\n\nimport (\n    "errors"\n    "os"\n\n    "github.com/joho/godotenv"\n)\n\ntype Config struct {\n    Port        string\n    DatabaseURL string\n    RedisURL    string\n    JWTSecret   string\n}\n\nfunc Load() (*Config, error) {\n    _ = godotenv.Load() // .env varsa oku\n    cfg := &Config{\n        Port:        getenv("APP_PORT", "3000"),\n        DatabaseURL: os.Getenv("DATABASE_URL"),\n        RedisURL:    os.Getenv("REDIS_URL"),\n        JWTSecret:   os.Getenv("JWT_SECRET"),\n    }\n    if cfg.DatabaseURL == "" {\n        return nil, errors.New("DATABASE_URL zorunlu")\n    }\n    if len(cfg.JWTSecret) < 32 {\n        return nil, errors.New("JWT_SECRET en az 32 karakter")\n    }\n    return cfg, nil\n}\n\nfunc getenv(k, def string) string {\n    if v := os.Getenv(k); v != "" {\n        return v\n    }\n    return def\n}\n```\n\n`.env.example`:\n```env\nAPP_PORT=3000\nDATABASE_URL=postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable\nREDIS_URL=redis://localhost:6379/0\nJWT_SECRET=degistir-bunu-en-az-32-karakter-olmalı\n```',
    dene="1. `internal/config` paketini yaz.\n2. `.env.example` oluştur; gerçek `.env` gitignore'da kalsın.\n3. `JWT_SECRET` kısa vererek validation hatasını gör.\n4. `go run ./cmd/api` ile doğru config'te başladığını doğrula.",
    hatalar=[
        ("Secret'ı koda hardcode", 'Ortam değişkeni veya secret manager kullan'),
        (".env'i git'e commit", 'Sadece .env.example commit et'),
        ('Config doğrulamasını atlamak', 'Başlangıçta zorunlu alanları kontrol et'),
        ('Her yerde os.Getenv çağırmak', "Tek Config struct'tan oku"),
    ],
    quiz=[
        ('Config struct neden tek yerde?', 'Tüm ayarları merkezi yönetmek ve doğrulamak için'),
        ('godotenv ne yapar?', 'Geliştirmede .env dosyasını ortam değişkenine yükler'),
        ('JWT_SECRET neden 32+ karakter?', 'Brute-force ve zayıf anahtar riskini azaltır'),
    ],
    odev="Config'e `LogLevel` ve `Environment` (dev/prod) ekle. Prod'da debug log kapalı olsun.",
    next_link='01-07-dependency-injection-manuel-wiring.md',
    next_title='Ders 4.1.7 — Dependency injection',
))

LESSONS.append(dict(
    file='01-07-dependency-injection-manuel-wiring.md',
    num='4.1.7',
    title='Dependency injection — manuel wiring',
    level='🟡',
    sure='30 dk',
    prereq='4.1.6',
    nedir="**Dependency Injection (DI)**, bir bileşenin ihtiyaç duyduğu bağımlılıkların **dışarıdan verilmesi**dir.\n\nTaskFlow'da `TaskService`, `TaskRepository` arayüzünü constructor'da alır — somut PostgreSQL repo'sunu kendisi oluşturmaz.\n\n**Benzetme:** Şef mutfağa malzemeyi kendisi yetiştirmez; tedarikçiden (main.go) alır.",
    neden='Service doğrudan `pgxpool` oluşturursa unit testte gerçek DB gerekir. Arayüz + constructor injection ile mock repository enjekte edilir. `main.go` tüm grafiği bir araya getirir (composition root).',
    nasil='```go\n// internal/repository/task_repo.go\ntype TaskRepository interface {\n    Insert(ctx context.Context, title string) (*Task, error)\n    GetByID(ctx context.Context, id int64) (*Task, error)\n}\n\n// internal/service/task_service.go\ntype TaskService struct { repo repository.TaskRepository }\n\nfunc NewTaskService(repo repository.TaskRepository) *TaskService {\n    return &TaskService{repo: repo}\n}\n\n// cmd/api/main.go — composition root\nfunc main() {\n    pool, _ := pgxpool.New(ctx, cfg.DatabaseURL)\n    taskRepo := repository.NewPostgresTaskRepo(pool)\n    taskSvc := service.NewTaskService(taskRepo)\n    taskH := handler.NewTaskHandler(taskSvc)\n    // ...\n}\n```\n\nTest:\n```go\ntype mockRepo struct{}\nfunc (m *mockRepo) Insert(ctx context.Context, title string) (*repository.Task, error) {\n    return &repository.Task{ID: 1, Title: title}, nil\n}\n\nfunc TestCreate(t *testing.T) {\n    svc := service.NewTaskService(&mockRepo{})\n    task, err := svc.Create(context.Background(), "test")\n    // assert...\n}\n```',
    dene="1. TaskRepository arayüzünü tanımla.\n2. main.go'da wiring yap.\n3. mockRepo ile service unit testi yaz; `go test ./internal/service/...` çalıştır.",
    hatalar=[
        ('Service içinde pool.New çağırmak', "Repository main'de oluşturulup enjekte edilsin"),
        ('Global değişkenle singleton', 'Constructor injection tercih et'),
        ('Arayüz yerine somut tip', 'Test için arayüz kullan'),
        ("Handler'a doğrudan repo vermek", 'Handler → Service → Repository zinciri'),
    ],
    quiz=[
        ('Composition root nedir?', 'Tüm bağımlılıkların birleştirildiği yer — genelde main.go'),
        ('DI neden test kolaylaştırır?', 'Mock bağımlılık enjekte edilebilir'),
        ('Manuel DI yeterli mi?', 'Küçük-orta projelerde evet; Wire/fx opsiyonel'),
    ],
    odev='UserService için mock repository ile 3 unit test yaz: Create başarılı, boş email, duplicate email.',
    next_link='01-08-google-wire-veya-uber-fx-opsiyonel.md',
    next_title='Ders 4.1.8 — google/wire',
))

LESSONS.append(dict(
    file='01-08-google-wire-veya-uber-fx-opsiyonel.md',
    num='4.1.8',
    title='google/wire veya uber/fx (opsiyonel)',
    level='🟡',
    sure='35 dk',
    prereq='4.1.7',
    nedir="Büyük projelerde manuel wiring uzayabilir. **google/wire** compile-time DI; **uber/fx** runtime DI framework'üdür.\n\nTaskFlow küçükken manuel wiring yeterli; 20+ bileşen olunca Wire otomatik `wire_gen.go` üretir.\n\n**Not:** Bu ders opsiyonel — önce manuel DI'ı iyi öğren.",
    neden="main.go 200 satır wiring içeriyorsa bakım zorlaşır. Wire provider set'leri ile bağımlılık grafiği declarative tanımlanır; derleme zamanında hata yakalanır (eksik provider).",
    nasil='### google/wire örneği\n\n```go\n// internal/di/wire.go\n//go:build wireinject\n\npackage di\n\nimport (\n    "github.com/google/wire"\n    "github.com/jackc/pgx/v5/pgxpool"\n    "github.com/you/taskflow/internal/handler"\n    "github.com/you/taskflow/internal/repository"\n    "github.com/you/taskflow/internal/service"\n)\n\nfunc InitializeApp(pool *pgxpool.Pool) *handler.TaskHandler {\n    wire.Build(\n        repository.NewPostgresTaskRepo,\n        wire.Bind(new(repository.TaskRepository), new(*repository.PostgresTaskRepo)),\n        service.NewTaskService,\n        handler.NewTaskHandler,\n    )\n    return nil\n}\n```\n\n```bash\ngo install github.com/google/wire/cmd/wire@latest\nwire ./internal/di\n```\n\nmain.go:\n```go\ntaskH := di.InitializeApp(pool)\n```',
    dene="1. Manuel wiring'li TaskFlow'u çiz (kağıt/kroki).\n2. Wire kur; tek handler için provider set dene.\n3. Wire vs manuel: satır sayısı ve okunabilirlik karşılaştır.",
    hatalar=[
        ('Küçük projede Wire zorunlu sanmak', 'Manuel wiring çoğu zaman yeterli'),
        ('wireinject build tag unutmak', '//go:build wireinject gerekli'),
        ('Runtime DI ile compile-time DI karıştırmak', 'Wire compile-time; fx runtime'),
        ('Provider döngüsü oluşturmak', 'Wire döngüsel bağımlılıkta hata verir'),
    ],
    quiz=[
        ('Wire ne zaman kod üretir?', 'wire komutu çalıştırıldığında, derleme öncesi'),
        ("fx'in farkı?", 'Runtime lifecycle ve hook yönetimi sunar'),
        ("TaskFlow'da hangisi önerilir?", 'Başlangıçta manuel; büyüyünce Wire değerlendir'),
    ],
    odev="Wire ile TaskHandler + UserHandler wiring'i yap. wire_gen.go'yu commit et; README'ye wire komutunu ekle.",
    next_link='01-09-makefile-make-run-make-test-make-build.md',
    next_title='Ders 4.1.9 — Makefile',
))

LESSONS.append(dict(
    file='01-09-makefile-make-run-make-test-make-build.md',
    num='4.1.9',
    title='Makefile — make run, make test, make build',
    level='🟡',
    sure='25 dk',
    prereq='4.1.8',
    nedir="**Makefile**, tekrarlayan geliştirme komutlarını kısa alias'lara bağlar: `make run`, `make test`, `make migrate`.\n\nTaskFlow ekibi aynı komutları kullanır; README'de uzun go/docker komutları yazmaya gerek kalmaz.",
    neden="Yeni geliştirici 'nasıl çalıştırırım?' sorusuna tek cevap: `make run`. CI pipeline da aynı hedefleri çağırır — dev ve CI tutarlı kalır.",
    nasil='```makefile\n# Makefile\n.PHONY: run test build migrate docker-up lint\n\nrun:\n\tgo run ./cmd/api\n\ntest:\n\tgo test ./... -count=1 -race\n\nbuild:\n\tCGO_ENABLED=0 go build -o bin/taskflow ./cmd/api\n\nmigrate:\n\tmigrate -path migrations -database "$(DATABASE_URL)" up\n\ndocker-up:\n\tdocker compose up -d\n\nlint:\n\tgolangci-lint run ./...\n\ndev: docker-up\n\tsleep 2\n\t$(MAKE) migrate\n\t$(MAKE) run\n```',
    dene="1. Makefile'ı proje köküne ekle.\n2. `make docker-up` → `make migrate` → `make run` zincirini dene.\n3. `make test` ile tüm testleri çalıştır.",
    hatalar=[
        ('Tab yerine space kullanmak', "Makefile'da satır başı TAB zorunlu"),
        ("Windows'ta make yok sanmak", 'choco install make veya WSL kullan'),
        ("Secret'ı Makefile'a yazmak", 'DATABASE_URL ortam değişkeninden gelsin'),
        ('.PHONY unutmak', 'Dosya adı çakışmasını önler'),
    ],
    quiz=[
        ('.PHONY ne işe yarar?', 'Hedefin dosya adı olmadığını belirtir'),
        ('make dev neden faydalı?', 'Docker + migrate + run tek komutta'),
        ("CI'da Makefile kullanılır mı?", 'Evet, tutarlılık için'),
    ],
    odev='`make seed` hedefi ekle: test kullanıcıları ve görevler eklesin. `make help` ile tüm hedefleri listele.',
    next_link='01-10-air-hot-reload-gelistirme.md',
    next_title='Ders 4.1.10 — air',
))

LESSONS.append(dict(
    file='01-10-air-hot-reload-gelistirme.md',
    num='4.1.10',
    title='air — hot reload geliştirme',
    level='🟡',
    sure='25 dk',
    prereq='4.1.9',
    nedir="**air**, Go dosyalarında değişiklik algılandığında uygulamayı otomatik yeniden derleyip başlatır.\n\n**Benzetme:** Canlı yayın provası — her düzeltmede 'yeniden başlat' tuşuna basmana gerek kalmaz.\n\nTaskFlow geliştirirken `air` ile `go run` yerine hot reload kullanırsın.",
    neden='Her kod değişikliğinde Ctrl+C + go run 30 sanat kaybettirir. air ile döngü: kaydet → otomatik rebuild → test et. Geliştirme hızı artar.',
    nasil='```toml\n# .air.toml\nroot = "."\ntmp_dir = "tmp"\n\n[build]\n  cmd = "go build -o ./tmp/taskflow ./cmd/api"\n  bin = "./tmp/taskflow"\n  include_ext = ["go", "tpl", "tmpl", "html"]\n  exclude_dir = ["tmp", "vendor", "migrations"]\n  delay = 1000\n\n[log]\n  time = true\n```\n\n```bash\ngo install github.com/air-verse/air@latest\nair\n```\n\n`.gitignore`:\n```\ntmp/\n```',
    dene="1. `.air.toml` oluştur; `air` ile TaskFlow'u başlat.\n2. Handler'da JSON alanı ekle; kaydet — otomatik restart logunu gör.\n3. Syntax hatası yap; air'in hata mesajını gözlemle.",
    hatalar=[
        ('tmp/ klasörünü commit etmek', ".gitignore'a ekle"),
        ("Production'da air kullanmak", 'Sadece geliştirme aracı'),
        ("migrate SQL'ini include etmek", 'exclude_dir ile migrations hariç tut'),
        ('air olmadan ekip standardı belirsiz', "README'de dev komutu: air veya make dev"),
    ],
    quiz=[
        ('air ne zaman tetiklenir?', 'İzlenen dosyalarda değişiklik algılandığında'),
        ('tmp_dir neden gerekli?', 'Derlenmiş binary geçici dizinde tutulur'),
        ('air vs go run farkı?', 'air otomatik yeniden başlatır; go run manuel'),
    ],
    odev="Makefile'a `make dev-air` ekle: docker-up sonrası air çalışsın. Ekip README'sine geliştirme akışını yaz.",
    next_link='02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md',
    next_title='Ders 4.2.1 — REST prensipleri',
))


# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.2 — REST API
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md',
    num='4.2.1',
    title='REST prensipleri — kaynak, temsil, durumsuzluk',
    level='🟡',
    sure='30 dk',
    prereq='4.1.10',
    nedir='**REST**, HTTP üzerinden kaynaklara (resource) erişim stilidir.\n\n- **Kaynak:** tasks, users, projects (TaskFlow varlıkları)\n- **Temsil:** JSON gövdesi\n- **Durumsuzluk:** Sunucu istemci oturumu tutmaz; her istek JWT veya API key taşır\n\n```\nGET    /v1/tasks/42   → tasks kaynağının 42 numaralı temsili\nPOST   /v1/tasks      → yeni task oluştur\nPUT    /v1/tasks/42   → tam güncelleme\nPATCH  /v1/tasks/42   → kısmi güncelleme\nDELETE /v1/tasks/42   → sil\n```',
    neden="Tutarsız endpoint isimlendirmesi (`/getTask`, `/createTask`) API tüketicisini zorlar. REST kaynak odaklı URL'ler ve HTTP fiilleri ile öngörülebilir API üretir.",
    nasil='TaskFlow REST route\'ları:\n\n```go\nv1 := app.Group("/v1")\ntasks := v1.Group("/tasks")\ntasks.Get("/", taskH.List)\ntasks.Post("/", taskH.Create)\ntasks.Get("/:id", taskH.GetByID)\ntasks.Put("/:id", taskH.Update)\ntasks.Delete("/:id", taskH.Delete)\n\nusers := v1.Group("/users")\nusers.Get("/", userH.List)\nusers.Post("/", userH.Register)\n```\n\nİsimlendirme kuralları:\n- Çoğul isim: `/tasks` ✓, `/task` ✗\n- Fiil URL\'de yok: `/tasks/42/complete` yerine `PATCH /tasks/42` + `{"status":"done"}`',
    dene='1. TaskFlow için REST endpoint tablosu çiz (method, path, açıklama).\n2. Postman veya curl ile GET/POST dene.\n3. Yanlış fiil kullanımını (`GET /v1/createTask`) neden kaçınacağını not al.',
    hatalar=[
        ("URL'de fiil kullanmak", 'HTTP method fiili taşır; path kaynak olmalı'),
        ('Tekil kaynak adı', 'Çoğul kullan: /tasks'),
        ('Durum bilgisini sadece sunucuda tutmak', 'JWT/API key ile istemci kimliği taşı'),
        ('Her işlem için POST', 'GET okuma, DELETE silme için uygun method seç'),
    ],
    quiz=[
        ("REST'te kaynak nedir?", 'URL ile tanımlanan domain varlığı (task, user)'),
        ('Durumsuzluk ne demek?', 'Sunucu istemci oturumu saklamaz'),
        ('POST /v1/tasks ne yapar?', 'Yeni task kaynağı oluşturur'),
    ],
    odev='TaskFlow `projects` kaynağı için REST tablosu ve 5 route tanımla; henüz handler yazmadan API sözleşmesi dokümanı oluştur.',
    next_link='02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md',
    next_title='Ders 4.2.2 — HTTP durum kodları',
))

LESSONS.append(dict(
    file='02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md',
    num='4.2.2',
    title='HTTP durum kodları — ne zaman 200, 201, 400, 401, 403, 404, 409, 422, 500?',
    level='🟡',
    sure='30 dk',
    prereq='4.2.1',
    nedir='HTTP durum kodları istemciye **sonucun sınıfını** söyler.\n\n| Kod | Ne zaman | TaskFlow örneği |\n|-----|----------|-----------------|\n| 200 | Başarılı okuma/güncelleme | GET /tasks/1 |\n| 201 | Kaynak oluşturuldu | POST /tasks |\n| 400 | Geçersiz istek formatı | Bozuk JSON |\n| 401 | Kimlik yok/geçersiz | JWT eksik |\n| 403 | Yetki yok | User admin paneline erişemez |\n| 404 | Kaynak yok | tasks/9999 |\n| 409 | Çakışma | Aynı email ile kayıt |\n| 422 | Doğrulama hatası | Boş title |\n| 500 | Sunucu hatası | DB bağlantı koptu |',
    neden="Her hataya 200 + `{error: true}` dönersen istemci retry/redirect kararını veremez. Doğru status kodu monitoring ve API client'ları için kritiktir.",
    nasil='```go\nfunc (h *TaskHandler) Create(c fiber.Ctx) error {\n    var req CreateTaskRequest\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    task, err := h.svc.Create(c.Context(), req)\n    if err != nil {\n        var ve *service.ValidationError\n        if errors.As(err, &ve) {\n            return fiber.NewError(fiber.StatusUnprocessableEntity, ve.Message)\n        }\n        return err\n    }\n    return c.Status(fiber.StatusCreated).JSON(task)\n}\n\nfunc (h *TaskHandler) GetByID(c fiber.Ctx) error {\n    id, _ := c.ParamsInt("id")\n    task, err := h.svc.GetByID(c.Context(), int64(id))\n    if errors.Is(err, repository.ErrNotFound) {\n        return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")\n    }\n    if err != nil {\n        return err\n    }\n    return c.JSON(task)\n}\n```',
    dene='1. Var olmayan task: `curl -i localhost:3000/v1/tasks/99999` → 404\n2. Bozuk JSON POST → 400\n3. Boş title POST → 422\n4. Authorization header olmadan korumalı route → 401',
    hatalar=[
        ('Her şeye 200 dönmek', 'Hata durumunda uygun 4xx/5xx kullan'),
        ('404 yerine 403 (kaynak gizleme)', 'Varlık gizleniyorsa 404 tercih et'),
        ("500'ü validation için kullanmak", '422 iş kuralı/doğrulama içindir'),
        ("201'de Location header unutmak", 'İsteğe bağlı: Location: /v1/tasks/42'),
    ],
    quiz=[
        ('201 ne zaman?', 'Yeni kaynak başarıyla oluşturulduğunda'),
        ('401 vs 403 farkı?', '401 kimlik yok; 403 kimlik var ama yetki yok'),
        ('409 örneği?', 'Duplicate email kaydı'),
    ],
    odev="TaskFlow endpoint'leri için status kod matrisi tablosu oluştur; ErrorHandler bu tabloya uygun map yapsın.",
    next_link='02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md',
    next_title='Ders 4.2.3 — Yanıt formatı',
))

LESSONS.append(dict(
    file='02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md',
    num='4.2.3',
    title='Tutarlı yanıt formatı (envelope): { success, data, error, meta }',
    level='🟡',
    sure='25 dk',
    prereq='4.2.2',
    nedir='**Envelope (zarf)** pattern, tüm API yanıtlarını aynı JSON yapısına sarar:\n\n```json\n{\n  "success": true,\n  "data": { "id": 1, "title": "Fiber öğren" },\n  "error": null,\n  "meta": { "page": 1, "total": 100 }\n}\n```\n\nHata durumunda:\n```json\n{\n  "success": false,\n  "data": null,\n  "error": { "code": "VALIDATION", "message": "başlık boş" }\n}\n```',
    neden='Bazı endpoint ham dizi, bazısı `{items:[]}` dönerse frontend karmaşıklaşır. Tek format parsing, hata gösterimi ve loglama kolaylaştırır.',
    nasil='```go\n// pkg/response/envelope.go\ntype Envelope struct {\n    Success bool        `json:"success"`\n    Data    interface{} `json:"data,omitempty"`\n    Error   *ErrorBody  `json:"error,omitempty"`\n    Meta    interface{} `json:"meta,omitempty"`\n}\n\n// internal/handler/task_handler.go\nfunc (h *TaskHandler) List(c fiber.Ctx) error {\n    page := c.QueryInt("page", 1)\n    limit := c.QueryInt("limit", 20)\n    tasks, total, err := h.svc.List(c.Context(), page, limit)\n    if err != nil {\n        return err\n    }\n    return c.JSON(response.Envelope{\n        Success: true,\n        Data:    tasks,\n        Meta:    pagination.NewMeta(page, limit, total),\n    })\n}\n```',
    dene="1. Tüm TaskFlow handler'larını Envelope formatına geçir.\n2. Başarılı ve hatalı yanıtları curl ile karşılaştır.\n3. Frontend veya jq ile ` .success` alanını filtrele.",
    hatalar=[
        ("Bazı endpoint'lerde ham JSON", 'Tüm public API envelope kullanmalı'),
        ('error alanında stack trace', "Production'da iç detay sızdırma"),
        ("meta'yı her yanıtta zorunlu kılmak", 'Sadece listelerde sayfalama meta'),
        ('success:false ama HTTP 200', 'HTTP status ile envelope tutarlı olsun'),
    ],
    quiz=[
        ("Envelope'un faydası?", 'Tutarlı parsing ve hata işleme'),
        ('meta ne zaman kullanılır?', 'Sayfalama, rate limit gibi ek bilgi'),
        ('error.code neden gerekli?', 'İstemci programatik hata ayrımı yapar'),
    ],
    odev='ErrorHandler envelope formatında hata dönsün; `VALIDATION`, `NOT_FOUND`, `INTERNAL` kodları tanımla.',
    next_link='02-04-api-versiyonlama-v1-v2-veya-header.md',
    next_title='Ders 4.2.4 — API versiyonlama',
))

LESSONS.append(dict(
    file='02-04-api-versiyonlama-v1-v2-veya-header.md',
    num='4.2.4',
    title='API versiyonlama: /v1/, /v2/ veya header',
    level='🟡',
    sure='25 dk',
    prereq='4.2.3',
    nedir='API değiştiğinde eski istemciler kırılmamalı. **Versiyonlama** bunu sağlar.\n\nYaygın yöntemler:\n1. **URL prefix:** `/v1/tasks`, `/v2/tasks` (TaskFlow tercihi)\n2. **Header:** `Accept: application/vnd.taskflow.v2+json`\n3. **Query:** `?version=2` (daha az tercih edilir)',
    neden="Task response'a zorunlu alan eklediğinde v1 istemcileri etkilenmemeli. v2'de yeni şema, v1 deprecated ama çalışır kalmalı.",
    nasil='```go\n// internal/router/router.go\nfunc Setup(app *fiber.App, deps *Deps) {\n    v1 := app.Group("/v1")\n    registerV1(v1, deps)\n\n    v2 := app.Group("/v2")\n    registerV2(v2, deps)\n}\n\nfunc registerV1(r fiber.Router, deps *Deps) {\n    r.Get("/tasks/:id", deps.TaskV1.GetByID)\n}\n\nfunc registerV2(r fiber.Router, deps *Deps) {\n    r.Get("/tasks/:id", deps.TaskV2.GetByID) // assignee alanı eklendi\n}\n```\n\nDeprecation header:\n```go\nc.Set("Deprecation", "true")\nc.Set("Sunset", "2026-12-31")\nc.Set("Link", "</v2/tasks>; rel="successor-version"")\n```',
    dene="1. v1 ve v2 task handler'ları farklı JSON dönsün.\n2. curl ile her iki versiyonu test et.\n3. v1 yanıtına Deprecation header ekle.",
    hatalar=[
        ("Breaking change'i v1'e eklemek", "Yeni davranış v2'de"),
        ('Versiyonsuz public API', 'En baştan /v1/ kullan'),
        ('Çok fazla aktif versiyon', '2-3 versiyon yeter; eskiyi sunset et'),
        ('Versiyonu sadece dokümante etmek', 'URL veya header ile zorunlu kıl'),
    ],
    quiz=[
        ('URL versiyonlama avantajı?', 'Basit, cache ve routing kolay'),
        ('Sunset header ne?', 'Versiyonun kaldırılacağı tarih'),
        ('TaskFlow neden /v1/ kullanır?', 'Açık, test edilebilir, standart'),
    ],
    odev="v2 task listesine `assignee_name` alanı ekle; v1 aynı kalsın. CHANGELOG.md'ye breaking/non-breaking ayrımı yaz.",
    next_link='02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md',
    next_title='Ders 4.2.5 — Sayfalama',
))

LESSONS.append(dict(
    file='02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md',
    num='4.2.5',
    title='Sayfalama: ?page=1&limit=20, cursor-based pagination',
    level='🟡',
    sure='30 dk',
    prereq='4.2.4',
    nedir="Büyük listeleri tek seferde döndürmek performansı öldürür. **Sayfalama** veriyi parçalara böler.\n\n**Offset (page/limit):** `?page=2&limit=20` → 21-40 arası kayıtlar\n**Cursor:** `?cursor=eyJpZCI6MTAwfQ&limit=20` → son görülen ID'den sonrası\n\nTaskFlow varsayılan: page=1, limit=20, max limit=100.",
    neden="10.000 task'ı tek JSON'da döndürmek hem DB hem network hem bellek yükü yaratır. Mobil istemci sayfa sayfa yükler.",
    nasil='Offset pagination:\n\n```go\nfunc (r *PostgresTaskRepo) List(ctx context.Context, page, limit int) ([]Task, int64, error) {\n    offset := (page - 1) * limit\n    var total int64\n    _ = r.pool.QueryRow(ctx, `SELECT COUNT(*) FROM tasks WHERE deleted_at IS NULL`).Scan(&total)\n\n    rows, err := r.pool.Query(ctx,\n        `SELECT id, title FROM tasks WHERE deleted_at IS NULL\n         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)\n    // ...\n    return tasks, total, err\n}\n```\n\nCursor pagination (büyük tablolar):\n```go\nfunc (r *PostgresTaskRepo) ListAfter(ctx context.Context, cursor int64, limit int) ([]Task, error) {\n    rows, err := r.pool.Query(ctx,\n        `SELECT id, title FROM tasks WHERE id > $1 AND deleted_at IS NULL\n         ORDER BY id LIMIT $2`, cursor, limit)\n    // ...\n}\n```',
    dene='1. GET /v1/tasks?page=1&limit=5 test et.\n2. meta.total_pages değerini doğrula.\n3. limit=1000 gönder; max limit ile kırpıldığını gör.',
    hatalar=[
        ('Limit üst sınırı olmaması', 'Max 100 gibi cap koy'),
        ('page=0 veya negatif', 'Normalize et: min 1'),
        ('COUNT(*) her istekte pahalı', 'Büyük tabloda cursor veya tahmini total'),
        ('Offset derin sayfalarda yavaş', 'Milyon satırda cursor tercih et'),
    ],
    quiz=[
        ('Offset vs cursor?', 'Offset basit; cursor büyük veride stabil performans'),
        ('meta.total ne işe yarar?', 'Toplam kayıt sayısı; UI sayfa sayısı hesaplar'),
        ('Default limit neden 20?', 'UX ve performans dengesi'),
    ],
    odev='Task listesine cursor-based alternatif endpoint ekle: GET /v1/tasks/cursor?after_id=100&limit=20',
    next_link='02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md',
    next_title='Ders 4.2.6 — Filtreleme',
))

LESSONS.append(dict(
    file='02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md',
    num='4.2.6',
    title='Filtreleme ve sıralama: ?sort=created_at&order=desc',
    level='🟡',
    sure='25 dk',
    prereq='4.2.5',
    nedir='İstemci listeyi **filtreleyip sıralayabilir:**\n\n```\nGET /v1/tasks?status=open&assignee=5&sort=created_at&order=desc\nGET /v1/tasks?q=fiber&sort=due_date&order=asc\n```\n\nQuery parametreleri filtre (WHERE) ve sıralama (ORDER BY) belirler.',
    neden="Tüm task'ları client'ta filtrelemek verimsiz. DB indeksli kolonlarda filtre yapmak hızlıdır.",
    nasil='```go\ntype TaskFilter struct {\n    Status   string\n    Assignee *int64\n    Query    string\n    Sort     string\n    Order    string\n}\n\nfunc (r *PostgresTaskRepo) ListFiltered(ctx context.Context, f TaskFilter, page, limit int) ([]Task, int64, error) {\n    allowedSort := map[string]string{\n        "created_at": "created_at",\n        "due_date":   "due_date",\n        "title":      "title",\n    }\n    sortCol := allowedSort[f.Sort]\n    if sortCol == "" {\n        sortCol = "created_at"\n    }\n    order := "DESC"\n    if strings.EqualFold(f.Order, "asc") {\n        order = "ASC"\n    }\n\n    qb := sq.Select("id", "title", "status").From("tasks").Where("deleted_at IS NULL")\n    if f.Status != "" {\n        qb = qb.Where(sq.Eq{"status": f.Status})\n    }\n    if f.Query != "" {\n        qb = qb.Where("title ILIKE ?", "%"+f.Query+"%")\n    }\n    qb = qb.OrderBy(sortCol + " " + order).Limit(uint64(limit)).Offset(uint64((page-1)*limit))\n    // squirrel veya manuel parametreli SQL\n}\n```\n\n**Whitelist zorunlu:** Kullanıcı girdisini doğrudan ORDER BY\'a koyma (SQL injection).',
    dene="1. status=open filtresi ile listele.\n2. sort=due_date&order=asc dene.\n3. sort=;DROP TABLE-- gönder; whitelist'in koruduğunu doğrula.",
    hatalar=[
        ("ORDER BY'da ham kullanıcı girdisi", 'Whitelist ile sütun seç'),
        ("ILIKE'de index yok", 'Sık aranan kolonlara index'),
        ('Çok fazla filtre kombinasyonu', 'Dokümante et; desteklenmeyeni yok say'),
        ('Default sort belirsiz', 'created_at DESC varsayılan'),
    ],
    quiz=[
        ('Whitelist neden gerekli?', 'SQL injection önleme'),
        ('ILIKE ne yapar?', 'Case-insensitive pattern eşleme (PostgreSQL)'),
        ('q parametresi tipik kullanım?', 'Başlıkta metin arama'),
    ],
    odev="TaskFilter'a due_before/due_after tarih filtresi ekle; OpenAPI query param dokümantasyonu yaz.",
    next_link='02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md',
    next_title="Ders 4.2.7 — CRUD endpoint'leri",
))

LESSONS.append(dict(
    file='02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md',
    num='4.2.7',
    title="CRUD endpoint'leri — kullanıcı yönetimi örneği",
    level='🟡',
    sure='40 dk',
    prereq='4.2.6',
    nedir='**CRUD** — Create, Read, Update, Delete. TaskFlow kullanıcı yönetimi tam REST CRUD örneğidir.\n\n| Method | Path | İşlem |\n|--------|------|-------|\n| POST | /v1/users | Kayıt |\n| GET | /v1/users | Liste |\n| GET | /v1/users/:id | Detay |\n| PUT | /v1/users/:id | Tam güncelleme |\n| PATCH | /v1/users/:id | Kısmi güncelleme |\n| DELETE | /v1/users/:id | Sil |',
    neden="Kullanıcı yönetimi auth modülünün temelidir. CRUD'u doğru kurmak JWT, RBAC derslerinin ön koşuludur.",
    nasil='```go\n// internal/handler/user_handler.go\ntype UserHandler struct { svc *service.UserService }\n\nfunc (h *UserHandler) Create(c fiber.Ctx) error {\n    var req service.CreateUserInput\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    user, err := h.svc.Create(c.Context(), req)\n    if err != nil {\n        return mapUserError(err)\n    }\n    return c.Status(fiber.StatusCreated).JSON(response.OK(user))\n}\n\nfunc (h *UserHandler) Update(c fiber.Ctx) error {\n    id, _ := c.ParamsInt("id")\n    var req service.UpdateUserInput\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    user, err := h.svc.Update(c.Context(), int64(id), req)\n    if err != nil {\n        return mapUserError(err)\n    }\n    return c.JSON(response.OK(user))\n}\n```\n\nRepository:\n```go\nfunc (r *PostgresUserRepo) Insert(ctx context.Context, u *User) error {\n    return r.pool.QueryRow(ctx,\n        `INSERT INTO users (email, name, password_hash) VALUES ($1,$2,$3) RETURNING id`,\n        u.Email, u.Name, u.PasswordHash).Scan(&u.ID)\n}\n```',
    dene='1. POST /v1/users ile kullanıcı oluştur.\n2. GET /v1/users/:id ile oku.\n3. PATCH ile name güncelle.\n4. DELETE ile sil; tekrar GET → 404.',
    hatalar=[
        ("password_hash'i JSON'da dönmek", 'Password alanını json:"-" ile gizle'),
        ("PUT'ta tüm alan zorunlu", 'PATCH ile kısmi güncelleme sun'),
        ('Silinen kullanıcıyı hard delete', 'Soft delete düşün (4.3.11)'),
        ('Email unique kontrolü yok', '409 Conflict döndür'),
    ],
    quiz=[
        ('PUT vs PATCH?', 'PUT tam kaynak; PATCH kısmi alan güncelleme'),
        ('Create hangi status?', '201 Created'),
        ("Password response'da olmalı mı?", 'Hayır, asla'),
    ],
    odev="User CRUD'un tamamını yaz; integration test ile POST→GET→PATCH→DELETE akışını doğrula.",
    next_link='02-08-errorhandler-merkezi-hata-yonetimi.md',
    next_title='Ders 4.2.8 — ErrorHandler',
))

LESSONS.append(dict(
    file='02-08-errorhandler-merkezi-hata-yonetimi.md',
    num='4.2.8',
    title='ErrorHandler — merkezi hata yönetimi',
    level='🟡',
    sure='30 dk',
    prereq='4.2.7',
    nedir="Fiber **ErrorHandler**, handler'lardan dönen hataları tek noktada yakalar ve tutarlı JSON üretir.\n\nHandler'da `return err` yeterli; status code ve mesaj ErrorHandler tarafından belirlenir.",
    neden="Her handler'da `c.Status(500).JSON(...)` tekrarı bakım kabusudur. Merkezi handler loglama, envelope formatı ve production'da stack trace gizleme sağlar.",
    nasil='```go\n// internal/middleware/error_handler.go\nfunc ErrorHandler(c fiber.Ctx, err error) error {\n    code := fiber.StatusInternalServerError\n    msg := "sunucu hatası"\n    errCode := "INTERNAL"\n\n    var fe *fiber.Error\n    if errors.As(err, &fe) {\n        code = fe.Code\n        msg = fe.Message\n        errCode = mapStatusToCode(fe.Code)\n    }\n\n    log.Printf("request_id=%v err=%v", c.Locals("request_id"), err)\n\n    return c.Status(code).JSON(response.Envelope{\n        Success: false,\n        Error:   &response.ErrorBody{Code: errCode, Message: msg},\n    })\n}\n\n// cmd/api/main.go\napp := fiber.New(fiber.Config{ErrorHandler: middleware.ErrorHandler})\n```',
    dene="1. ErrorHandler'ı bağla.\n2. Bilerek 404 ve 500 tetikle; envelope formatını doğrula.\n3. Production modunda internal error mesajının generic olduğunu kontrol et.",
    hatalar=[
        ("Handler'da her hatayı manuel JSON'lamak", 'return fiber.NewError veya return err'),
        ("Stack trace client'a göndermek", 'Sadece logla'),
        ("ErrorHandler'da panic yutmak", 'panic recovery ayrı middleware'),
        ("Log'da request_id olmaması", 'RequestID middleware ile eşle'),
    ],
    quiz=[
        ('ErrorHandler ne zaman çalışır?', 'Handler error döndürdüğünde'),
        ('fiber.Error avantajı?', 'HTTP status + mesaj taşır'),
        ("Production'da 500 mesajı?", 'Generic; detay logda'),
    ],
    odev="ErrorHandler'a `ValidationError`, `NotFoundError` custom tip desteği ekle; errCode otomatik eşlensin.",
    next_link='02-09-fiber-newerror-fiber-newerrorf.md',
    next_title='Ders 4.2.9 — fiber.NewError',
))

LESSONS.append(dict(
    file='02-09-fiber-newerror-fiber-newerrorf.md',
    num='4.2.9',
    title='fiber.NewError, fiber.NewErrorf',
    level='🟡',
    sure='20 dk',
    prereq='4.2.8',
    nedir='`fiber.NewError(code, message)` ve `fiber.NewErrorf(code, format, args...)` HTTP status taşıyan hata oluşturur.\n\nErrorHandler `*fiber.Error` tipini tanır ve doğru status ile yanıt verir.',
    neden='`errors.New("not found")` status bilgisi taşımaz; ErrorHandler 500 döner. fiber.NewError ile 404/403/422 açıkça belirtilir.',
    nasil='```go\nfunc (h *TaskHandler) GetByID(c fiber.Ctx) error {\n    id, err := c.ParamsInt("id")\n    if err != nil || id <= 0 {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz id")\n    }\n    task, err := h.svc.GetByID(c.Context(), int64(id))\n    if errors.Is(err, repository.ErrNotFound) {\n        return fiber.NewErrorf(fiber.StatusNotFound, "görev %d bulunamadı", id)\n    }\n    if err != nil {\n        return err // 500\n    }\n    return c.JSON(response.OK(task))\n}\n```',
    dene='1. Geçersiz id ile GET → 400\n2. Olmayan id → 404, mesajda id görünsün\n3. ErrorHandler log çıktısını incele',
    hatalar=[
        ('fmt.Errorf ile 404 dönmeye çalışmak', 'fiber.NewError kullan'),
        ('Sensitive bilgiyi error mesajına yazmak', 'Generic mesaj; detay logda'),
        ('Her yerde magic number', 'const veya helper: ErrNotFound()'),
        ("Error'u swallow etmek", 'return etmeyi unutma'),
    ],
    quiz=[
        ('NewError vs errors.New?', 'NewError HTTP code taşır'),
        ('NewErrorf ne zaman?', 'Formatlı mesaj gerektiğinde'),
        ("ErrorHandler fiber.Error'ı nasıl ayırır?", 'errors.As ile'),
    ],
    odev="internal/apperr paketi oluştur: NotFound(msg), BadRequest(msg) helper'ları fiber.NewError dönsün.",
    next_link='02-10-validation-hatalari-422-unprocessable-entity.md',
    next_title='Ders 4.2.10 — Validation 422',
))

LESSONS.append(dict(
    file='02-10-validation-hatalari-422-unprocessable-entity.md',
    num='4.2.10',
    title='Validation hataları → 422 Unprocessable Entity',
    level='🟡',
    sure='25 dk',
    prereq='4.2.9',
    nedir='**422 Unprocessable Entity**, istek JSON olarak geçerli ama **iş kuralları/doğrulama** başarısız olduğunda kullanılır.\n\n400 = bozuk JSON/syntax; 422 = anlaşıldı ama reddedildi (boş title, geçersiz email).',
    neden='400 ile validation karışırsa istemci JSON parser mı field mı hatalı ayırt edemez. 422 ile form alanı hataları gösterilebilir.',
    nasil='```go\ntype CreateTaskRequest struct {\n    Title    string `json:"title" validate:"required,min=1,max=200"`\n    DueDate  string `json:"due_date" validate:"omitempty,datetime=2006-01-02"`\n}\n\nfunc (h *TaskHandler) Create(c fiber.Ctx) error {\n    var req CreateTaskRequest\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    if errs := validate.Struct(req); len(errs) > 0 {\n        return c.Status(fiber.StatusUnprocessableEntity).JSON(response.Envelope{\n            Success: false,\n            Error:   &response.ErrorBody{Code: "VALIDATION", Message: "doğrulama hatası"},\n            Data:    errs, // field → message map\n        })\n    }\n    // ...\n}\n```\n\ngo-playground/validator ile struct tag doğrulama yaygındır.',
    dene='1. Boş title POST → 422 + field hataları\n2. Bozuk JSON → 400\n3. 200 karakterden uzun title → 422',
    hatalar=[
        ('Validation için 400 kullanmak', '422 tercih et'),
        ('Tek generic mesaj', 'Alan bazlı hata listesi dön'),
        ("Service'te Fiber status", 'Service ValidationError dönsün; handler map etsin'),
        ("Client-side validation'a güvenmek", 'Sunucu tarafı zorunlu'),
    ],
    quiz=[
        ('400 vs 422?', '400 format; 422 semantik/doğrulama'),
        ('validate tag ne yapar?', 'Struct alanı kurallarını tanımlar'),
        ('Data alanında ne döner?', 'Field hata listesi'),
    ],
    odev='User register için email format, password min 8 karakter validation; 422 yanıtında fields array döndür.',
    next_link='02-11-redirect-api-ve-flash-mesajlar.md',
    next_title='Ders 4.2.11 — Redirect API',
))

LESSONS.append(dict(
    file='02-11-redirect-api-ve-flash-mesajlar.md',
    num='4.2.11',
    title='Redirect API ve flash mesajlar',
    level='🟡',
    sure='20 dk',
    prereq='4.2.10',
    nedir="Saf REST API'ler genelde JSON döner; **redirect** (302/303) ve **flash mesaj** daha çok server-rendered web içindir.\n\nYine de TaskFlow'da OAuth callback, eski URL yönlendirme veya hybrid (API + admin panel) senaryolarda gerekebilir.",
    neden='POST sonrası tarayıcıyı başka sayfaya yönlendirmek için 303 See Other kullanılır. Flash mesaj bir sonraki istekte gösterilecek geçici bildirimdir (session/cookie).',
    nasil='```go\n// OAuth callback örneği\napp.Get("/auth/callback", func(c fiber.Ctx) error {\n    code := c.Query("code")\n    token, err := exchangeCode(code)\n    if err != nil {\n        return c.Redirect().To("/login?error=oauth_failed")\n    }\n    c.Cookie(&fiber.Cookie{\n        Name:     "tf_session",\n        Value:    token,\n        HTTPOnly: true,\n        Secure:   true,\n        SameSite: "Lax",\n    })\n    return c.Redirect().Status(fiber.StatusSeeOther).To("/dashboard")\n})\n\n// Flash (session store ile — 4.4.5)\nsession.Set("flash", "Görev oluşturuldu")\nreturn c.Redirect().To("/tasks")\n```',
    dene='1. Basit redirect route yaz; curl -I ile Location header kontrol et.\n2. 303 vs 302 farkını dokümante et.\n3. API-only client için redirect yerine JSON tercih et.',
    hatalar=[
        ("API client'a HTML redirect", "JSON API'de 201 + body yeterli"),
        ("Flash'ı kalıcı cookie yapmak", 'Tek kullanımlık; okuyunca sil'),
        ('Open redirect açığı', 'To() URL whitelist'),
        ("POST redirect'te 302", '303 See Other tercih et'),
    ],
    quiz=[
        ('303 ne zaman?', "POST sonrası GET'e yönlendirme"),
        ('Flash mesaj nerede saklanır?', 'Session veya imzalı cookie'),
        ('TaskFlow REST API redirect kullanır mı?', 'Genelde hayır; OAuth hariç'),
    ],
    odev='OAuth callback mock route yaz; başarılı/başarısız redirect senaryolarını test et.',
    next_link='02-12-content-negotiation-ve-accept-header.md',
    next_title='Ders 4.2.12 — Content negotiation',
))

LESSONS.append(dict(
    file='02-12-content-negotiation-ve-accept-header.md',
    num='4.2.12',
    title='Content negotiation ve Accept header',
    level='🟡',
    sure='20 dk',
    prereq='4.2.11',
    nedir='**Content negotiation**, istemcinin tercih ettiği yanıt formatını `Accept` header ile belirtmesidir.\n\n```\nAccept: application/json\nAccept: application/xml\nAccept: application/vnd.taskflow.v1+json\n```\n\nTaskFlow varsayılan: JSON; XML desteği opsiyonel.',
    neden='Aynı endpoint farklı format dönebilir (JSON/XML). Accept ile istemci kontrol eder. API versiyonlama header tabanlı yapılıyorsa Accept kullanılır.',
    nasil='```go\nfunc (h *TaskHandler) GetByID(c fiber.Ctx) error {\n    task, err := h.svc.GetByID(c.Context(), id)\n    if err != nil {\n        return err\n    }\n    accept := c.Get("Accept")\n    if strings.Contains(accept, "application/xml") {\n        c.Set("Content-Type", "application/xml")\n        return xml.NewEncoder(c).Encode(task)\n    }\n    return c.JSON(task)\n}\n\n// Veya middleware\napp.Use(func(c fiber.Ctx) error {\n    if c.Get("Accept") == "" {\n        c.Set("Accept", "application/json")\n    }\n    return c.Next()\n})\n```',
    dene='1. Accept: application/json ile GET\n2. Desteklenmeyen Accept → 406 Not Acceptable dene\n3. Content-Type request header ile JSON POST',
    hatalar=[
        ('Accept kontrolü olmadan XML varsaymak', 'Default JSON'),
        ('406 dönmeyi unutmak', 'Desteklenmeyen format reddedilsin'),
        ('Charset belirtmemek', 'application/json; charset=utf-8'),
        ("Her endpoint'te negotiation", 'Merkezi middleware veya helper'),
    ],
    quiz=[
        ('Accept header ne belirtir?', 'İstemcinin tercih ettiği yanıt formatı'),
        ('406 ne zaman?', 'İstenen format sunulamıyorsa'),
        ('TaskFlow neden sadece JSON?', 'Basitlik; mobil/SPA yeterli'),
    ],
    odev='Accept middleware yaz: sadece application/json kabul et; diğerlerine 406 döndür.',
    next_link='02-13-hateoas-temelleri-opsiyonel.md',
    next_title='Ders 4.2.13 — HATEOAS',
))

LESSONS.append(dict(
    file='02-13-hateoas-temelleri-opsiyonel.md',
    num='4.2.13',
    title='HATEOAS temelleri (opsiyonel)',
    level='🟡',
    sure='25 dk',
    prereq='4.2.12',
    nedir='**HATEOAS** (Hypermedia as the Engine of Application State), yanıtta ilgili aksiyonların **link** olarak verilmesidir.\n\n```json\n{\n  "id": 42,\n  "title": "Fiber öğren",\n  "_links": {\n    "self": {"href": "/v1/tasks/42"},\n    "assignee": {"href": "/v1/users/3"},\n    "complete": {"href": "/v1/tasks/42/complete", "method": "POST"}\n  }\n}\n```',
    neden="İstemci URL'leri hardcode etmez; API evrim geçirince linkler güncellenir. Tam REST ideali hypermedia içerir; pratikte birçok API sadece JSON döner.",
    nasil='```go\ntype TaskResponse struct {\n    ID     int64       `json:"id"`\n    Title  string      `json:"title"`\n    Links  TaskLinks   `json:"_links"`\n}\n\ntype TaskLinks struct {\n    Self     Link `json:"self"`\n    Assignee Link `json:"assignee,omitempty"`\n}\n\ntype Link struct {\n    Href   string `json:"href"`\n    Method string `json:"method,omitempty"`\n}\n\nfunc toTaskResponse(t *repository.Task, baseURL string) TaskResponse {\n    return TaskResponse{\n        ID: t.ID, Title: t.Title,\n        Links: TaskLinks{\n            Self: Link{Href: fmt.Sprintf("%s/v1/tasks/%d", baseURL, t.ID)},\n        },\n    }\n}\n```',
    dene="1. Task GET yanıtına _links ekle.\n2. Link href'lerin doğru olduğunu curl ile kontrol et.\n3. HATEOAS olmadan vs ile client kod farkını yaz.",
    hatalar=[
        ('Her yanıtta aşırı link', 'Sadece anlamlı ilişkiler'),
        ('Relative vs absolute URL karışıklığı', "Base URL config'ten"),
        ('Link method belirtmemek', 'Non-GET aksiyonlarda method ekle'),
        ("HATEOAS'ı zorunlu sanmak", 'Opsiyonel; ekip kararı'),
    ],
    quiz=[
        ('HATEOAS amacı?', 'İstemciye navigasyon linkleri sağlamak'),
        ('_links self ne?', "Kaynağın kendi URL'i"),
        ('Neden opsiyonel?', "Basit JSON API'ler çoğu zaman yeterli"),
    ],
    odev="Task listesinde her öğeye self link ekle; README'de HATEOAS kullanıp kullanmadığını ve nedenini açıkla.",
    next_link='02-14-api-dokumantasyonu-swagger-openapi.md',
    next_title='Ders 4.2.14 — Swagger',
))

LESSONS.append(dict(
    file='02-14-api-dokumantasyonu-swagger-openapi.md',
    num='4.2.14',
    title='API dokümantasyonu — Swagger/OpenAPI',
    level='🟡',
    sure='35 dk',
    prereq='4.2.13',
    nedir="**OpenAPI (Swagger)**, REST API'nin makine ve insan okunabilir spesifikasyonudur.\n\nTaskFlow endpoint'leri, request/response şemaları ve auth gereksinimleri tek YAML/JSON dosyasında tanımlanır; Swagger UI ile tarayıcıda test edilir.",
    neden="Dokümantasyon kod ile senkron kalmazsa güvenilmez olur. swaggo/swag ile Go comment'lerinden spec üretmek popülerdir.",
    nasil='```go\n// @title TaskFlow API\n// @version 1.0\n// @host localhost:3000\n// @BasePath /v1\n\n// CreateTask godoc\n// @Summary      Görev oluştur\n// @Tags         tasks\n// @Accept       json\n// @Produce      json\n// @Param        body  body  CreateTaskRequest  true  "Görev"\n// @Success      201   {object}  response.Envelope\n// @Failure      422   {object}  response.Envelope\n// @Router       /tasks [post]\nfunc (h *TaskHandler) Create(c fiber.Ctx) error { /* ... */ }\n```\n\n```bash\ngo install github.com/swaggo/swag/cmd/swag@latest\nswag init -g cmd/api/main.go -o docs\n```\n\nFiber\'da swagger UI:\n```go\nimport swagger "github.com/gofiber/swagger/v2"\napp.Get("/swagger/*", swagger.HandlerDefault)\napp.Static("/swagger", "./docs")\n```',
    dene="1. swag init çalıştır.\n2. /swagger/index.html aç.\n3. POST /tasks'ı UI'dan dene.",
    hatalar=[
        ("Swagger'ı manuel güncellemek", 'Comment veya codegen ile otomatik'),
        ('Auth header dokümante etmemek', '@Security Bearer'),
        ("Production'da swagger açık", "Dev/staging'de aç; prod'da kapat"),
        ('Örnek response eksik', '@Success ile şema belirt'),
    ],
    quiz=[
        ('OpenAPI ne sağlar?', 'Standart API spesifikasyonu'),
        ('swag init ne üretir?', 'docs/swagger.json ve docs.go'),
        ('Swagger UI faydası?', 'Tarayıcıdan canlı test'),
    ],
    odev="TaskFlow'un tüm v1 endpoint'lerini swag ile dokümante et; CI'da swag init drift kontrolü ekle.",
    next_link='03-01-sql-temelleri-select-insert-update-delete-join.md',
    next_title='Ders 4.3.1 — SQL temelleri',
))


# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.3 — SQL / PostgreSQL
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='03-01-sql-temelleri-select-insert-update-delete-join.md',
    num='4.3.1',
    title='SQL temelleri — SELECT, INSERT, UPDATE, DELETE, JOIN',
    level='🟡',
    sure='35 dk',
    prereq='4.2.14',
    nedir="**SQL**, ilişkisel veritabanına sorgu dilidir. TaskFlow'da temel operasyonlar:\n\n- **SELECT** — okuma\n- **INSERT** — ekleme\n- **UPDATE** — güncelleme\n- **DELETE** — silme\n- **JOIN** — tabloları birleştirme",
    neden="Go kodu yazmadan önce SQL'i psql'de test etmek sorgu doğruluğunu hızlandırır. JOIN ile task + assignee tek sorguda gelir.",
    nasil="TaskFlow şeması:\n\n```sql\nCREATE TABLE users (\n    id BIGSERIAL PRIMARY KEY,\n    email TEXT UNIQUE NOT NULL,\n    name TEXT NOT NULL\n);\n\nCREATE TABLE tasks (\n    id BIGSERIAL PRIMARY KEY,\n    title TEXT NOT NULL,\n    status TEXT DEFAULT 'open',\n    assignee_id BIGINT REFERENCES users(id),\n    created_at TIMESTAMPTZ DEFAULT NOW()\n);\n```\n\nTemel sorgular:\n```sql\n-- INSERT\nINSERT INTO tasks (title, assignee_id) VALUES ('Fiber öğren', 1) RETURNING *;\n\n-- SELECT\nSELECT id, title, status FROM tasks WHERE status = 'open' ORDER BY created_at DESC;\n\n-- UPDATE\nUPDATE tasks SET status = 'done' WHERE id = 42;\n\n-- DELETE\nDELETE FROM tasks WHERE id = 42;\n\n-- JOIN\nSELECT t.id, t.title, u.name AS assignee\nFROM tasks t\nLEFT JOIN users u ON u.id = t.assignee_id\nWHERE t.status = 'open';\n```",
    dene="1. docker compose postgres'e bağlan.\n2. Tabloları oluştur; örnek veri ekle.\n3. JOIN sorgusunu çalıştır; sonucu kontrol et.",
    hatalar=[
        ('SELECT * her yerde', 'Sadece gerekli kolonları seç'),
        ('JOIN yerine N+1', 'İlişkili veriyi tek sorguda al'),
        ("WHERE'siz UPDATE/DELETE", 'Her zaman koşul koy'),
        ('String birleştirme ile SQL', 'Parametreli sorgu ($1) kullan'),
    ],
    quiz=[
        ('LEFT JOIN ne zaman?', 'Sağ tabloda eşleşme olmasa da sol satırları getir'),
        ('RETURNING ne yapar?', 'INSERT/UPDATE sonrası satır döndürür'),
        ('Foreign key faydası?', 'Referans bütünlüğü sağlar'),
    ],
    odev='projects tablosu ekle; tasks.project_id FK ile bağla. 3 tablolu JOIN sorgusu yaz.',
    next_link='03-02-postgresql-kurulumu-docker-ile.md',
    next_title='Ders 4.3.2 — PostgreSQL Docker',
))

LESSONS.append(dict(
    file='03-02-postgresql-kurulumu-docker-ile.md',
    num='4.3.2',
    title='PostgreSQL kurulumu (Docker ile)',
    level='🟡',
    sure='25 dk',
    prereq='4.3.1',
    nedir='TaskFlow geliştirmede PostgreSQL **Docker Compose** ile çalıştırılır — yerel makineye kalıcı kurulum gerekmez.\n\n```yaml\nservices:\n  postgres:\n    image: postgres:16-alpine\n    environment:\n      POSTGRES_USER: taskflow\n      POSTGRES_PASSWORD: secret\n      POSTGRES_DB: taskflow\n    ports:\n      - "5432:5432"\n    volumes:\n      - pgdata:/var/lib/postgresql/data\nvolumes:\n  pgdata:\n```',
    neden="Ekip aynı PG sürümünü kullanır. Volume ile veri container yeniden başlatınca korunur. Production'a yakın ortam sağlar.",
    nasil='```bash\ndocker compose up -d postgres\ndocker compose exec postgres psql -U taskflow -d taskflow -c "SELECT version();"\n```\n\nDATABASE_URL:\n```\npostgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable\n```\n\nHealthcheck (docker-compose):\n```yaml\nhealthcheck:\n  test: ["CMD-SHELL", "pg_isready -U taskflow"]\n  interval: 5s\n  timeout: 5s\n  retries: 5\n```',
    dene="1. docker compose up -d\n2. psql ile bağlan; \\dt ile tabloları listele\n3. Container'ı restart et; verinin kaldığını doğrula",
    hatalar=[
        ("Şifreyi repo'ya commit", ".env kullan; compose'da env_file"),
        ('Volume olmadan çalışmak', 'pgdata volume tanımla'),
        ('Port çakışması', '5432 meşgulsa host port değiştir'),
        ("sslmode=disable production'da", "Prod'da SSL zorunlu"),
    ],
    quiz=[
        ('pgdata volume ne için?', 'Veritabanı dosyalarını kalıcı tutar'),
        ('pg_isready ne yapar?', "PostgreSQL'in bağlantı kabul ettiğini kontrol eder"),
        ('Alpine image avantajı?', 'Küçük image boyutu'),
    ],
    odev="docker-compose'a pgAdmin veya adminer ekle (opsiyonel). README'ye kurulum adımlarını yaz.",
    next_link='03-03-database-sql-pgx-baglanti-pool.md',
    next_title='Ders 4.3.3 — pgx pool',
))

LESSONS.append(dict(
    file='03-03-database-sql-pgx-baglanti-pool.md',
    num='4.3.3',
    title='database/sql + pgx — bağlantı, pool',
    level='🟡',
    sure='30 dk',
    prereq='4.3.2',
    nedir="**pgx**, PostgreSQL için yüksek performanslı Go driver'ıdır. `pgxpool` bağlantı havuzu yönetir — her istekte yeni TCP bağlantısı açmaz.\n\nTaskFlow `github.com/jackc/pgx/v5/pgxpool` kullanır.",
    neden='Her HTTP isteğinde yeni DB bağlantısı açmak yavaş ve kaynak tüketir. Pool hazır bağlantıları yeniden kullanır.',
    nasil='```go\n// internal/database/postgres.go\npackage database\n\nimport (\n    "context"\n    "time"\n\n    "github.com/jackc/pgx/v5/pgxpool"\n)\n\nfunc NewPool(ctx context.Context, url string) (*pgxpool.Pool, error) {\n    cfg, err := pgxpool.ParseConfig(url)\n    if err != nil {\n        return nil, err\n    }\n    cfg.MaxConns = 20\n    cfg.MinConns = 2\n    cfg.MaxConnLifetime = time.Hour\n    cfg.MaxConnIdleTime = 30 * time.Minute\n\n    pool, err := pgxpool.NewWithConfig(ctx, cfg)\n    if err != nil {\n        return nil, err\n    }\n    if err := pool.Ping(ctx); err != nil {\n        pool.Close()\n        return nil, err\n    }\n    return pool, nil\n}\n```\n\nSorgu:\n```go\nvar title string\nerr := pool.QueryRow(ctx, `SELECT title FROM tasks WHERE id = $1`, id).Scan(&title)\n```',
    dene='1. Pool oluştur; Ping başarılı mı kontrol et.\n2. 10 paralel goroutine ile QueryRow çalıştır.\n3. Yanlış URL ile hata mesajını incele.',
    hatalar=[
        ('pool.Close unutmak', "defer pool.Close() main'de"),
        ('Context kullanmamak', 'QueryRow(ctx, ...) timeout için'),
        ('Her sorguda pool.New', 'Tek pool uygulama boyunca'),
        ('Scan tip uyumsuzluğu', 'Kolon tipleri Go değişkenleriyle eşleşmeli'),
    ],
    quiz=[
        ('Pool ne sağlar?', 'Bağlantı yeniden kullanımı ve sınır'),
        ('$1 placeholder neden?', 'SQL injection önleme'),
        ('Ping ne zaman?', 'Başlangıçta bağlantı doğrulama'),
    ],
    odev="Health endpoint'e DB ping ekle: SELECT 1 başarısızsa 503 dönsün.",
    next_link='03-04-migration-golang-migrate-veya-goose.md',
    next_title='Ders 4.3.4 — Migration',
))

LESSONS.append(dict(
    file='03-04-migration-golang-migrate-veya-goose.md',
    num='4.3.4',
    title='Migration: golang-migrate veya goose',
    level='🟡',
    sure='30 dk',
    prereq='4.3.3',
    nedir='**Migration**, veritabanı şema değişikliklerini versiyonlu SQL dosyalarıyla yönetir.\n\n```\nmigrations/\n├── 000001_create_users.up.sql\n├── 000001_create_users.down.sql\n├── 000002_create_tasks.up.sql\n└── 000002_create_tasks.down.sql\n```',
    neden="Manuel ALTER TABLE ekip ve ortamlar arasında kaybolur. Migration dosyaları git'te; CI/CD otomatik uygular.",
    nasil='```sql\n-- migrations/000001_create_users.up.sql\nCREATE TABLE users (\n    id BIGSERIAL PRIMARY KEY,\n    email TEXT UNIQUE NOT NULL,\n    name TEXT NOT NULL,\n    created_at TIMESTAMPTZ DEFAULT NOW()\n);\n\n-- migrations/000001_create_users.down.sql\nDROP TABLE IF EXISTS users;\n```\n\ngolang-migrate:\n```bash\ngo install -tags \'postgres\' github.com/golang-migrate/migrate/v4/cmd/migrate@latest\nmigrate -path migrations -database "$DATABASE_URL" up\nmigrate -path migrations -database "$DATABASE_URL" down 1\n```\n\nMakefile:\n```makefile\nmigrate:\n\tmigrate -path migrations -database "$(DATABASE_URL)" up\n```',
    dene="1. İlk migration'ı yaz ve up uygula.\n2. \\dt ile tabloyu gör.\n3. down 1 ile geri al; tekrar up.",
    hatalar=[
        ('Down migration yazmamak', 'Geri alma için down.sql şart'),
        ("Migration'ı manuel prod'da çalıştırmak", "CI/CD pipeline'a ekle"),
        ("Veri migration'ını schema ile karıştırmak", 'Ayrı dosya/adım'),
        ('Çakışan versiyon numarası', 'Sıralı numara; ekip koordinasyonu'),
    ],
    quiz=[
        ('up vs down?', 'up uygular; down geri alır'),
        ("Migration neden git'te?", "Şema değişikliği kod review'dan geçer"),
        ('goose alternatifi?', 'Go tabanlı migration aracı'),
    ],
    odev="tasks tablosu migration'ı yaz; status enum CHECK constraint ekle. make migrate hedefi çalışsın.",
    next_link='03-05-repository-pattern-sql-sorgulari.md',
    next_title='Ders 4.3.5 — Repository pattern',
))

LESSONS.append(dict(
    file='03-05-repository-pattern-sql-sorgulari.md',
    num='4.3.5',
    title='Repository pattern — SQL sorguları',
    level='🟡',
    sure='35 dk',
    prereq='4.3.4',
    nedir='**Repository**, veri erişim kodunu tek pakette toplar. Service SQL bilmez; arayüz üzerinden konuşur.\n\nTaskFlow: `TaskRepository` interface + `PostgresTaskRepo` implementasyonu.',
    neden="SQL dağılırsa değişiklik zorlaşır. Testte mock repo kullanılır. Yarın read replica veya farklı DB'ye geçiş service'i etkilemez.",
    nasil='```go\n// internal/repository/task_repo.go\ntype Task struct {\n    ID        int64     `json:"id"`\n    Title     string    `json:"title"`\n    Status    string    `json:"status"`\n    CreatedAt time.Time `json:"created_at"`\n}\n\nvar ErrNotFound = errors.New("kayit bulunamadi")\n\ntype TaskRepository interface {\n    Insert(ctx context.Context, title string) (*Task, error)\n    GetByID(ctx context.Context, id int64) (*Task, error)\n    List(ctx context.Context, limit, offset int) ([]Task, error)\n}\n\ntype PostgresTaskRepo struct { pool *pgxpool.Pool }\n\nfunc (r *PostgresTaskRepo) GetByID(ctx context.Context, id int64) (*Task, error) {\n    var t Task\n    err := r.pool.QueryRow(ctx,\n        `SELECT id, title, status, created_at FROM tasks WHERE id = $1 AND deleted_at IS NULL`, id,\n    ).Scan(&t.ID, &t.Title, &t.Status, &t.CreatedAt)\n    if errors.Is(err, pgx.ErrNoRows) {\n        return nil, ErrNotFound\n    }\n    return &t, err\n}\n```',
    dene="1. TaskRepository arayüzünü tamamla.\n2. Integration test: gerçek DB'ye Insert + GetByID.\n3. ErrNotFound'u handler'da 404'e map et.",
    hatalar=[
        ("Repository'de HTTP status", 'Sadece domain error döndür'),
        ('SELECT * Scan', 'Explicit kolon listesi'),
        ("ErrNoRows'u ignore", "ErrNotFound'a çevir"),
        ('Context skip', 'Tüm metotlara ctx geçir'),
    ],
    quiz=[
        ('Repository neden interface?', 'Mock ve alternatif implementasyon'),
        ('pgx.ErrNoRows ne?', 'Sorgu sonuç dönmedi'),
        ('SQL nerede yaşar?', 'Yalnızca repository implementasyonunda'),
    ],
    odev='UserRepository yaz: FindByEmail, Insert. Duplicate email için özel error tipi tanımla.',
    next_link='03-06-transaction-begin-commit-rollback.md',
    next_title='Ders 4.3.6 — Transaction',
))

LESSONS.append(dict(
    file='03-06-transaction-begin-commit-rollback.md',
    num='4.3.6',
    title='Transaction: Begin, Commit, Rollback',
    level='🟡',
    sure='30 dk',
    prereq='4.3.5',
    nedir="**Transaction**, birden fazla SQL işlemini atomik yapar — hepsi başarılı veya hiçbiri.\n\nTaskFlow örneği: görev oluştur + aktivite logu kaydı tek transaction'da.",
    neden='İlk INSERT başarılı, ikinci fail olursa yarım veri kalır. Transaction ACID garantisi verir.',
    nasil="```go\nfunc (r *PostgresTaskRepo) CreateWithLog(ctx context.Context, title string, userID int64) (*Task, error) {\n    tx, err := r.pool.Begin(ctx)\n    if err != nil {\n        return nil, err\n    }\n    defer tx.Rollback(ctx) // commit olmazsa geri al\n\n    var t Task\n    err = tx.QueryRow(ctx,\n        `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title, status, created_at`, title,\n    ).Scan(&t.ID, &t.Title, &t.Status, &t.CreatedAt)\n    if err != nil {\n        return nil, err\n    }\n\n    _, err = tx.Exec(ctx,\n        `INSERT INTO activity_logs (user_id, action, task_id) VALUES ($1, 'create', $2)`,\n        userID, t.ID,\n    )\n    if err != nil {\n        return nil, err\n    }\n\n    if err := tx.Commit(ctx); err != nil {\n        return nil, err\n    }\n    return &t, nil\n}\n```",
    dene="1. Transaction ile iki INSERT yaz.\n2. İkinci INSERT'i bilerek boz; hiçbir satır kalmadığını doğrula.\n3. defer Rollback pattern'ini incele.",
    hatalar=[
        ('Commit unutmak', 'defer Rollback + başarıda Commit'),
        ('Uzun transaction', 'Kısa tut; lock süresini azalt'),
        ('Transaction içinde HTTP çağrısı', 'Sadece DB işlemleri'),
        ('Nested transaction karmaşası', 'pgx savepoint veya tek tx'),
    ],
    quiz=[
        ('defer Rollback neden güvenli?', 'Commit sonrası Rollback no-op'),
        ('ACID ne?', 'Atomicity, Consistency, Isolation, Durability'),
        ('Ne zaman transaction?', 'Birden fazla yazma atomik olmalıysa'),
    ],
    odev='Transfer benzeri: task assignee değiştir + log — tek transaction. Test: hata durumunda rollback.',
    next_link='03-07-sqlc-sql-den-tip-guvenli-go-kodu.md',
    next_title='Ders 4.3.7 — sqlc',
))

LESSONS.append(dict(
    file='03-07-sqlc-sql-den-tip-guvenli-go-kodu.md',
    num='4.3.7',
    title="sqlc — SQL'den tip güvenli Go kodu",
    level='🟡',
    sure='35 dk',
    prereq='4.3.6',
    nedir='**sqlc**, SQL dosyalarını okuyup tip güvenli Go repository kodu üretir. Runtime ORM değil; compile-time code generation.\n\n```\nqueries/tasks.sql  →  internal/db/tasks.sql.go (generated)\n```',
    neden="El yazımı Scan hataları compile time'da yakalanır. SQL açık kalır; GORM magic query yok.",
    nasil='```yaml\n# sqlc.yaml\nversion: "2"\nsql:\n  - engine: "postgresql"\n    queries: "queries/"\n    schema: "migrations/"\n    gen:\n      go:\n        package: "db"\n        out: "internal/db"\n```\n\n```sql\n-- queries/tasks.sql\n-- name: GetTask :one\nSELECT id, title, status, created_at FROM tasks\nWHERE id = $1 AND deleted_at IS NULL;\n\n-- name: CreateTask :one\nINSERT INTO tasks (title) VALUES ($1)\nRETURNING id, title, status, created_at;\n```\n\n```bash\nsqlc generate\n```\n\nKullanım:\n```go\nqueries := db.New(pool)\ntask, err := queries.GetTask(ctx, 42)\n```',
    dene="1. sqlc kur; queries/tasks.sql yaz.\n2. sqlc generate çalıştır.\n3. Üretilen kodu repository'de kullan.",
    hatalar=[
        ('Generated kodu elle edit', 'sqlc regenerate ile güncelle'),
        ('Schema sync eksik', 'migrations/ sqlc schema kaynağı'),
        ('sqlc + raw SQL karışık', 'Tutarlı strateji seç'),
        ("Generate'i CI'da unutmak", 'make generate hedefi'),
    ],
    quiz=[
        ('sqlc ORM mü?', "Hayır; SQL'den Go kodu üretir"),
        (':one :many ne?', "Dönüş satır sayısı hint'i"),
        ('Avantaj?', 'Tip güvenliği ve explicit SQL'),
    ],
    odev="TaskFlow task sorgularını sqlc'ye taşı; Makefile'a sqlc generate ekle.",
    next_link='03-08-ent-schema-first-orm-alternatif.md',
    next_title='Ders 4.3.8 — ent ORM',
))

LESSONS.append(dict(
    file='03-08-ent-schema-first-orm-alternatif.md',
    num='4.3.8',
    title='ent — schema-first ORM (alternatif)',
    level='🟡',
    sure='35 dk',
    prereq='4.3.7',
    nedir="**ent** (Facebook), Go schema-first ORM'dir. Entity şeması Go kodu; migration ve CRUD codegen üretir.\n\nTaskFlow alternatif stack: pgx+sqlc yerine ent — ekip tercihine bağlı.",
    neden="Karmaşık ilişkiler (edge) ve graph traversal ent'te kolay. Tip güvenli query builder sunar. sqlc'den farklı: schema Go'da tanımlanır.",
    nasil='```go\n// ent/schema/task.go\npackage schema\n\nimport (\n    "entgo.io/ent"\n    "entgo.io/ent/schema/field"\n)\n\ntype Task struct { ent.Schema }\n\nfunc (Task) Fields() []ent.Field {\n    return []ent.Field{\n        field.String("title").NotEmpty(),\n        field.String("status").Default("open"),\n    }\n}\n```\n\n```bash\ngo run -mod=mod entgo.io/ent/cmd/ent generate ./ent/schema\n```\n\nKullanım:\n```go\nclient, _ := ent.Open("postgres", dsn)\ntask, err := client.Task.Create().SetTitle("Fiber").Save(ctx)\ntasks, err := client.Task.Query().Where(task.StatusEQ("open")).All(ctx)\n```',
    dene='1. ent init; Task entity tanımla.\n2. generate + migrate.\n3. Create/Query dene; sqlc ile karşılaştır.',
    hatalar=[
        ('ent + raw SQL karışık', 'Strateji seç; ikisini bilinçli kullan'),
        ('Schema değişince regenerate unutmak', "ent generate CI'da"),
        ('Küçük projede ent ağırlığı', "Basit CRUD'da sqlc yeterli olabilir"),
        ('Edge tanımını atlama', "İlişkiler schema'da explicit"),
    ],
    quiz=[
        ('ent schema-first ne demek?', 'Şema Go kodunda; SQL codegen'),
        ('sqlc vs ent?', 'sqlc SQL yazarsın; ent Go schema yazarsın'),
        ('Ne zaman ent?', "Karmaşık ilişki graph'ları"),
    ],
    odev='Task-User ilişkisini ent edge ile kur; assigned tasks query yaz.',
    next_link='03-09-connection-pool-ayarlari.md',
    next_title='Ders 4.3.9 — Connection pool',
))

LESSONS.append(dict(
    file='03-09-connection-pool-ayarlari.md',
    num='4.3.9',
    title='Connection pool ayarları',
    level='🟡',
    sure='25 dk',
    prereq='4.3.8',
    nedir='pgxpool **MaxConns**, **MinConns**, **MaxConnLifetime** ile havuz davranışını ayarlar.\n\nTaskFlow varsayılan: MaxConns=20, MinConns=2 — trafiğe göre tune edilir.',
    neden='MaxConns çok yüksekse PostgreSQL max_connections aşılır. Çok düşükse istekler bekler. Lifetime eski bağlantıları yeniler (LB failover).',
    nasil='```go\ncfg, _ := pgxpool.ParseConfig(databaseURL)\ncfg.MaxConns = int32(cfgFromEnv("DB_MAX_CONNS", 20))\ncfg.MinConns = int32(cfgFromEnv("DB_MIN_CONNS", 2))\ncfg.MaxConnLifetime = time.Hour\ncfg.MaxConnIdleTime = 30 * time.Minute\ncfg.HealthCheckPeriod = time.Minute\n\npool, _ := pgxpool.NewWithConfig(ctx, cfg)\n```\n\nİzleme:\n```go\nstat := pool.Stat()\nlog.Printf("pool: acquired=%d idle=%d total=%d",\n    stat.AcquiredConns(), stat.IdleConns(), stat.TotalConns())\n```',
    dene='1. MaxConns=2 yap; 10 paralel sorgu at; bekleme gözlemle.\n2. pool.Stat() logla.\n3. PostgreSQL max_connections değerini kontrol et.',
    hatalar=[
        ('Default pool sınırsız sanmak', 'MaxConns explicit ayarla'),
        ("Prod'da dev ayarı", 'Ortama göre config'),
        ('Pool stat izlememek', "Metrics'e ekle"),
        ('Her replica için aynı MaxConns', 'Toplam bağlantıyı hesapla'),
    ],
    quiz=[
        ('MaxConns ne sınırlar?', 'Eşzamanlı açık bağlantı sayısı'),
        ('MinConns neden?', 'Soğuk başlangıç gecikmesini azaltır'),
        ('MaxConnLifetime?', 'Eski bağlantıları periyodik yeniler'),
    ],
    odev='Load test (vegeta/k6) ile pool stat logla; optimal MaxConns tahmini yap.',
    next_link='03-10-n-1-sorgu-problemi-ve-cozumu.md',
    next_title='Ders 4.3.10 — N+1 problemi',
))

LESSONS.append(dict(
    file='03-10-n-1-sorgu-problemi-ve-cozumu.md',
    num='4.3.10',
    title='N+1 sorgu problemi ve çözümü',
    level='🟡',
    sure='30 dk',
    prereq='4.3.9',
    nedir='**N+1 problemi:** 1 sorgu liste getirir, N sorgu her satır için ilişkili veri çeker.\n\nTaskFlow: 20 task listele + her biri için assignee GET → 21 sorgu.',
    neden='Performans çöker; DB yükü artar. Kullanıcı sayısı arttıkça latency lineer büyür.',
    nasil='Kötü:\n```go\ntasks, _ := repo.ListTasks(ctx)\nfor i := range tasks {\n    tasks[i].Assignee, _ = repo.GetUser(ctx, tasks[i].AssigneeID) // N sorgu!\n}\n```\n\nİyi — JOIN:\n```go\nrows, _ := pool.Query(ctx, `\n    SELECT t.id, t.title, u.id, u.name\n    FROM tasks t\n    LEFT JOIN users u ON u.id = t.assignee_id\n    WHERE t.deleted_at IS NULL\n    LIMIT $1 OFFSET $2`, limit, offset)\n```\n\nİyi — IN batch:\n```go\nusers, _ := repo.GetUsersByIDs(ctx, assigneeIDs) // tek sorgu\nuserMap := map[int64]User{}\nfor _, u := range users { userMap[u.ID] = u }\n```',
    dene='1. N+1 kod yaz; pgx log veya EXPLAIN ANALYZE ile sorgu sayısını say.\n2. JOIN versiyonuna geç; karşılaştır.\n3. 100 task listesinde süre farkını ölç.',
    hatalar=[
        ('ORM lazy load farkında olmamak', 'Log/trace ile sorgu sayısını izle'),
        ('Her ilişki için JOIN cartesian', 'Dikkatli join veya batch'),
        ('Cache olmadan tekrar tekrar user çekmek', 'Redis cache (4.4)'),
        ("N+1'i test ortamında fark etmemek", 'Integration test + query count'),
    ],
    quiz=[
        ('N+1 nasıl oluşur?', 'Döngüde her kayıt için ayrı sorgu'),
        ('JOIN çözümü?', 'Tek sorguda ilişkili veri'),
        ('IN batch ne zaman?', 'Çok kolon JOIN karmaşıksa'),
    ],
    odev="Task list endpoint'ini JOIN ile optimize et; önce/sonra sorgu sayısı raporu yaz.",
    next_link='03-11-soft-delete-pattern.md',
    next_title='Ders 4.3.11 — Soft delete',
))

LESSONS.append(dict(
    file='03-11-soft-delete-pattern.md',
    num='4.3.11',
    title='Soft delete pattern',
    level='🟡',
    sure='25 dk',
    prereq='4.3.10',
    nedir='**Soft delete**, kaydı fiziksel silmek yerine `deleted_at` timestamp işaretler.\n\n```sql\nALTER TABLE tasks ADD COLUMN deleted_at TIMESTAMPTZ;\n-- DELETE yerine:\nUPDATE tasks SET deleted_at = NOW() WHERE id = $1;\n-- Okuma:\nSELECT * FROM tasks WHERE deleted_at IS NULL;\n```',
    neden='Yanlışlıkla silinen task geri getirilebilir. Audit ve compliance için geçmiş korunur. FK cascade sorunları azalır.',
    nasil='```go\nfunc (r *PostgresTaskRepo) Delete(ctx context.Context, id int64) error {\n    tag, err := r.pool.Exec(ctx,\n        `UPDATE tasks SET deleted_at = NOW() WHERE id = $1 AND deleted_at IS NULL`, id)\n    if err != nil {\n        return err\n    }\n    if tag.RowsAffected() == 0 {\n        return ErrNotFound\n    }\n    return nil\n}\n\nfunc (r *PostgresTaskRepo) List(ctx context.Context, limit, offset int) ([]Task, error) {\n    rows, err := r.pool.Query(ctx,\n        `SELECT id, title FROM tasks WHERE deleted_at IS NULL\n         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)\n    // ...\n}\n```\n\nPartial index:\n```sql\nCREATE INDEX idx_tasks_active ON tasks (id) WHERE deleted_at IS NULL;\n```',
    dene="1. deleted_at kolonu migration ekle.\n2. Delete sonrası GET → 404.\n3. DB'de satırın durduğunu psql ile gör.",
    hatalar=[
        ('WHERE deleted_at IS NULL unutmak', "Tüm SELECT'lere ekle"),
        ('Unique constraint soft delete çakışması', 'Partial unique index kullan'),
        ('Soft delete + hard delete karışıklığı', 'Politika net olsun'),
        ('deleted_at index yok', 'Performans için partial index'),
    ],
    quiz=[
        ('Soft delete vs hard delete?', 'Soft: işaretle; hard: satır sil'),
        ('Partial index faydası?', 'Sadece aktif kayıtları indeksler'),
        ('Restore nasıl?', 'deleted_at = NULL yap'),
    ],
    odev='Soft delete + Restore endpoint (admin): PATCH /v1/tasks/:id/restore.',
    next_link='03-12-index-ve-sorgu-optimizasyonu-temel.md',
    next_title='Ders 4.3.12 — Index optimizasyonu',
))

LESSONS.append(dict(
    file='03-12-index-ve-sorgu-optimizasyonu-temel.md',
    num='4.3.12',
    title='Index ve sorgu optimizasyonu (temel)',
    level='🟡',
    sure='30 dk',
    prereq='4.3.11',
    nedir="**Index**, sorgu hızlandıran B-tree yapısıdır. Sık filtrelenen/sıralanan kolonlara index eklenir.\n\n```sql\nCREATE INDEX idx_tasks_status_created ON tasks (status, created_at DESC)\nWHERE deleted_at IS NULL;\n\nEXPLAIN ANALYZE\nSELECT id, title FROM tasks\nWHERE status = 'open' AND deleted_at IS NULL\nORDER BY created_at DESC LIMIT 20;\n```",
    neden='Milyon satırda seq scan saniyeler sürer; index ms seviyesine indirir. Yanlış index yazma/okuma maliyetini artırır.',
    nasil="```sql\n-- Sık sorgu: assignee'ye göre açık tasklar\nCREATE INDEX idx_tasks_assignee_status ON tasks (assignee_id, status)\nWHERE deleted_at IS NULL;\n\n-- Email lookup (login)\nCREATE UNIQUE INDEX idx_users_email ON users (email) WHERE deleted_at IS NULL;\n```\n\nGo tarafında gereksiz kolon seçme:\n```go\n// Kötü: SELECT *\n// İyi:\n`SELECT id, title, status FROM tasks WHERE id = $1`\n```\n\nVacuum/analyze (ops):\n```sql\nANALYZE tasks;\n```",
    dene='1. EXPLAIN ANALYZE index öncesi/sonrası karşılaştır.\n2. \\d tasks ile index listesini gör.\n3. Unused index araştır (pg_stat_user_indexes).',
    hatalar=[
        ('Her kolona index', 'Yazma yavaşlar; seçici ol'),
        ('EXPLAIN kullanmamak', 'Planı görmeden optimize etme'),
        ("Index'e uymayan ORDER BY", 'Index kolon sırasına dikkat'),
        ("LIKE '%x%' index beklentisi", 'Leading wildcard index kullanamaz'),
    ],
    quiz=[
        ('EXPLAIN ANALYZE ne gösterir?', 'Sorgu planı ve gerçek süre'),
        ('Composite index sırası?', 'Eşitlik filtresi önce, range sonra'),
        ('Partial index ne?', 'WHERE koşullu alt küme indeksi'),
    ],
    odev='TaskFlow slow query logla; en yavaş 3 sorgu için EXPLAIN raporu ve index önerisi yaz.',
    next_link='04-01-redis-kurulumu-docker.md',
    next_title='Ders 4.4.1 — Redis kurulumu',
))


# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.4 — Redis
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='04-01-redis-kurulumu-docker.md',
    num='4.4.1',
    title='Redis kurulumu (Docker)',
    level='🟡',
    sure='20 dk',
    prereq='4.3.12',
    nedir='**Redis**, bellek içi key-value store\'dur. TaskFlow\'da cache, session, rate limit için kullanılır.\n\nDocker Compose:\n```yaml\n  redis:\n    image: redis:7-alpine\n    ports:\n      - "6379:6379"\n    volumes:\n      - redisdata:/data\n    command: redis-server --appendonly yes\nvolumes:\n  redisdata:\n```',
    neden='PostgreSQL disk tabanlıdır; sık okunan veri için yavaş. Redis ms altı latency ile cache katmanı sağlar.',
    nasil='```bash\ndocker compose up -d redis\ndocker compose exec redis redis-cli ping\n# PONG\n\ndocker compose exec redis redis-cli SET taskflow:ping ok EX 60\ndocker compose exec redis redis-cli GET taskflow:ping\n```\n\nREDIS_URL:\n```\nredis://localhost:6379/0\n```\n\nHealthcheck:\n```yaml\nhealthcheck:\n  test: ["CMD", "redis-cli", "ping"]\n  interval: 5s\n```',
    dene='1. Redis container başlat.\n2. redis-cli ile SET/GET dene.\n3. Container restart; AOF ile veri kalıyor mu kontrol et.',
    hatalar=[
        ("Redis'i production'da şifresiz bırakmak", 'requirepass veya ACL'),
        ("6379'i public açmak", 'Sadece internal network'),
        ('Persistence ihtiyacını yok saymak', 'AOF/RDB stratejisi belirle'),
        ('Key namespace kullanmamak', 'taskflow: prefix'),
    ],
    quiz=[
        ('Redis ne tür veri store?', 'In-memory key-value'),
        ('appendonly ne?', 'AOF persistence modu'),
        ('DB 0 ne?', 'Varsayılan Redis logical database'),
    ],
    odev="docker-compose redis servisine healthcheck ve volume ekle; README'ye redis-cli komutlarını yaz.",
    next_link='04-02-go-redis-client.md',
    next_title='Ders 4.4.2 — go-redis',
))

LESSONS.append(dict(
    file='04-02-go-redis-client.md',
    num='4.4.2',
    title='go-redis client',
    level='🟡',
    sure='25 dk',
    prereq='4.4.1',
    nedir="**go-redis/v9**, Go için resmi Redis client'ıdır. Connection pool, context, cluster desteği sunar.\n\nTaskFlow `github.com/redis/go-redis/v9` kullanır.",
    neden="HTTP handler'dan doğrudan redis-cli çağrılamaz. Typed Go client ile Get/Set/Del operasyonları güvenli yapılır.",
    nasil='```go\n// internal/cache/redis.go\npackage cache\n\nimport (\n    "context"\n    "github.com/redis/go-redis/v9"\n)\n\nfunc NewRedis(url string) (*redis.Client, error) {\n    opt, err := redis.ParseURL(url)\n    if err != nil {\n        return nil, err\n    }\n    client := redis.NewClient(opt)\n    if err := client.Ping(context.Background()).Err(); err != nil {\n        return nil, err\n    }\n    return client, nil\n}\n\n// Kullanım\nfunc Example(ctx context.Context, rdb *redis.Client) error {\n    return rdb.Set(ctx, "taskflow:task:42", `{"title":"Fiber"}`, 0).Err()\n}\n\nval, err := rdb.Get(ctx, "taskflow:task:42").Result()\nif err == redis.Nil {\n    // cache miss\n}\n```',
    dene="1. NewRedis helper yaz; main'de bağlan.\n2. Set/Get/Delete döngüsünü test et.\n3. redis.Nil cache miss'i handle et.",
    hatalar=[
        ('context.Background her yerde', 'Request ctx ile timeout'),
        ("redis.Nil'i error sanmak", 'Cache miss normal durum'),
        ('Client Close unutmak', "defer rdb.Close() shutdown'da"),
        ('Key prefix olmadan isim', 'taskflow: namespace'),
    ],
    quiz=[
        ('redis.Nil ne?', 'Key bulunamadı (cache miss)'),
        ('ParseURL ne yapar?', "REDIS_URL'den option üretir"),
        ('Ping neden?', 'Başlangıçta bağlantı doğrulama'),
    ],
    odev="Redis client'ı DI ile service'e enjekte et; health check'e redis ping ekle.",
    next_link='04-03-cache-aside-pattern.md',
    next_title='Ders 4.4.3 — Cache-aside',
))

LESSONS.append(dict(
    file='04-03-cache-aside-pattern.md',
    num='4.4.3',
    title='Cache-aside pattern',
    level='🟡',
    sure='30 dk',
    prereq='4.4.2',
    nedir="**Cache-aside:** Uygulama önce cache'e bakar; yoksa DB'den okur ve cache'e yazar.\n\n```\nGET task/42:\n  1. Redis GET taskflow:task:42\n  2. miss → PostgreSQL SELECT\n  3. Redis SET + TTL\n  4. döndür\n```",
    neden="Sık okunan task detayı DB yükünü %90 azaltabilir. Cache-aside en yaygın ve anlaşılır pattern'dir.",
    nasil='```go\nfunc (s *TaskService) GetByID(ctx context.Context, id int64) (*repository.Task, error) {\n    key := fmt.Sprintf("taskflow:task:%d", id)\n\n    if val, err := s.rdb.Get(ctx, key).Result(); err == nil {\n        var t repository.Task\n        if json.Unmarshal([]byte(val), &t) == nil {\n            return &t, nil\n        }\n    }\n\n    task, err := s.repo.GetByID(ctx, id)\n    if err != nil {\n        return nil, err\n    }\n\n    if b, err := json.Marshal(task); err == nil {\n        _ = s.rdb.Set(ctx, key, b, 5*time.Minute).Err()\n    }\n    return task, nil\n}\n\nfunc (s *TaskService) Update(ctx context.Context, id int64, title string) (*repository.Task, error) {\n    task, err := s.repo.Update(ctx, id, title)\n    if err != nil {\n        return nil, err\n    }\n    _ = s.rdb.Del(ctx, fmt.Sprintf("taskflow:task:%d", id)).Err()\n    return task, nil\n}\n```',
    dene="1. İlk GET → DB log; ikinci GET → cache hit.\n2. Update sonrası cache invalidate.\n3. TTL dolunca yeniden DB'den yükle.",
    hatalar=[
        ('Invalidate unutmak', "Update/Delete'te cache sil"),
        ('TTL olmadan cache', 'Stale data riski'),
        ("Cache failure'da 500", 'Redis down → DB fallback'),
        ("Büyük objeleri cache'lemek", 'Boyut limiti koy'),
    ],
    quiz=[
        ('Cache-aside akışı?', 'Read cache → miss DB → write cache'),
        ('Invalidate ne zaman?', 'Veri değişince'),
        ('Redis down olursa?', "DB'den oku; degrade gracefully"),
    ],
    odev="TaskService'e cache-aside ekle; log'da cache hit/miss say.",
    next_link='04-04-fiber-cache-middleware-redis-storage.md',
    next_title='Ders 4.4.4 — Fiber cache middleware',
))

LESSONS.append(dict(
    file='04-04-fiber-cache-middleware-redis-storage.md',
    num='4.4.4',
    title='Fiber cache middleware + Redis storage',
    level='🟡',
    sure='30 dk',
    prereq='4.4.3',
    nedir="Fiber **cache middleware**, GET yanıtlarını otomatik cache'ler. Redis storage ile multi-instance paylaşımlı cache olur.\n\nTaskFlow: public task listesi kısa süre cache'lenebilir.",
    neden='Handler seviyesinde manuel cache tekrarlıdır. Middleware ile route bazlı TTL tanımlanır.',
    nasil='```go\nimport (\n    "github.com/gofiber/fiber/v3/middleware/cache"\n    redisStorage "github.com/gofiber/storage/redis/v3"\n)\n\nstore := redisStorage.New(redisStorage.Config{\n    Host:     "localhost",\n    Port:     6379,\n    Database: 0,\n    Prefix:   "taskflow:http:",\n})\n\napp.Use(cache.New(cache.Config{\n    Storage:      store,\n    Expiration:   30 * time.Second,\n    CacheControl: true,\n    KeyGenerator: func(c fiber.Ctx) string {\n        return c.Method() + c.Path() + c.Request().URI().QueryString()\n    },\n}))\n\n// Sadece belirli route\napp.Get("/v1/tasks/public", cache.New(cache.Config{\n    Storage:    store,\n    Expiration: 60 * time.Second,\n}), taskH.ListPublic)\n```',
    dene='1. GET /v1/tasks/public iki kez çağır; ikincisi hızlı mı?\n2. POST sonrası cache invalidation gözlemle.\n3. Farklı query string farklı cache key.',
    hatalar=[
        ("POST/PUT cache'lemek", 'Sadece idempotent GET'),
        ("Auth'lu yanıtı global cache", 'Kullanıcı bazlı key veya cacheleme'),
        ("In-memory cache multi-pod'da", 'Redis storage kullan'),
        ('Çok uzun TTL', 'Stale list riski'),
    ],
    quiz=[
        ('KeyGenerator ne?', "Cache key'i istekten üretir"),
        ('Neden Redis storage?', "Pod'lar arası paylaşım"),
        ('Cache-Control header?', 'CDN/browser hint'),
    ],
    odev="Public task list route'una 60s cache middleware ekle; X-Cache-Hit custom header ile hit göster.",
    next_link='04-05-session-store-olarak-redis.md',
    next_title='Ders 4.4.5 — Session store',
))

LESSONS.append(dict(
    file='04-05-session-store-olarak-redis.md',
    num='4.4.5',
    title='Session store olarak Redis',
    level='🟡',
    sure='30 dk',
    prereq='4.4.4',
    nedir="**Session**, kullanıcı oturum verisini sunucu tarafında saklar. Redis store ile stateless API pod'ları session paylaşır.\n\nTaskFlow admin paneli veya OAuth flash mesajları için session kullanılabilir.",
    neden="In-memory session tek pod'da kalır; load balancer arkasında kaybolur. Redis merkezi session store'dur.",
    nasil='```go\nimport (\n    "github.com/gofiber/fiber/v3/middleware/session"\n    redisStorage "github.com/gofiber/storage/redis/v3"\n)\n\nstore := redisStorage.New(redisStorage.Config{\n    Host: "localhost", Port: 6379, Prefix: "taskflow:session:",\n})\n\nsess := session.New(session.Config{\n    Storage:    store,\n    CookieName: "tf_sid",\n    Expiration: 24 * time.Hour,\n})\n\napp.Post("/login-form", func(c fiber.Ctx) error {\n    s := sess.Get(c)\n    s.Set("user_id", 42)\n    if err := s.Save(); err != nil {\n        return err\n    }\n    return c.Redirect().To("/dashboard")\n})\n\napp.Get("/dashboard", func(c fiber.Ctx) error {\n    s := sess.Get(c)\n    uid := s.Get("user_id")\n    if uid == nil {\n        return c.Redirect().To("/login")\n    }\n    return c.JSON(fiber.Map{"user_id": uid})\n})\n```',
    dene='1. Session set/get dene.\n2. Cookie tf_sid tarayıcıda görünsün.\n3. redis-cli KEYS taskflow:session:* ile session key.',
    hatalar=[
        ("JWT API'de session zorlamak", 'SPA API genelde JWT; session web UI'),
        ("Session'da hassas veri", 'Minimal data; token değil user_id'),
        ('Secure/HttpOnly cookie unutmak', 'Production cookie flags'),
        ('Session fixation', 'Login sonrası session regenerate'),
    ],
    quiz=[
        ('Session vs JWT?', 'Session sunucuda; JWT istemcide taşınır'),
        ('Redis store faydası?', 'Multi-instance paylaşım'),
        ('Expiration ne?', 'Session TTL'),
    ],
    odev="Flash mesaj pattern: session.Set('flash', msg) + redirect; bir sonraki GET'te oku ve sil.",
    next_link='04-06-rate-limiter-store-olarak-redis.md',
    next_title='Ders 4.4.6 — Rate limiter',
))

LESSONS.append(dict(
    file='04-06-rate-limiter-store-olarak-redis.md',
    num='4.4.6',
    title='Rate limiter store olarak Redis',
    level='🟡',
    sure='25 dk',
    prereq='4.4.5',
    nedir="**Rate limiting**, istemci/IP başına istek sayısını sınırlar. Redis store ile tüm pod'lar aynı sayacı görür.\n\nTaskFlow: login endpoint brute-force koruması — 5 istek/dk/IP.",
    neden='DDoS ve credential stuffing saldırılarını yavaşlatır. API adil kullanım sağlar.',
    nasil='```go\nimport (\n    "github.com/gofiber/fiber/v3/middleware/limiter"\n    redisStorage "github.com/gofiber/storage/redis/v3"\n)\n\nstore := redisStorage.New(redisStorage.Config{\n    Host: "localhost", Port: 6379, Prefix: "taskflow:rl:",\n})\n\napp.Use(limiter.New(limiter.Config{\n    Storage:    store,\n    Max:        100,\n    Expiration: 1 * time.Minute,\n    KeyGenerator: func(c fiber.Ctx) string {\n        return c.IP()\n    },\n}))\n\napp.Post("/v1/auth/login", limiter.New(limiter.Config{\n    Storage:    store,\n    Max:        5,\n    Expiration: 1 * time.Minute,\n    KeyGenerator: func(c fiber.Ctx) string {\n        return "login:" + c.IP()\n    },\n}), authH.Login)\n```',
    dene="1. Login'e 6 hızlı istek → 429 Too Many Requests.\n2. 1 dk bekle; tekrar dene.\n3. Retry-After header kontrol et.",
    hatalar=[
        ('In-memory limiter multi-pod', 'Redis store şart'),
        ("Tüm API'ye agresif limit", 'Route bazlı farklı limit'),
        ('IP behind proxy yanlış', 'X-Forwarded-For trusted proxy'),
        ('429 mesajı belirsiz', 'Retry-After ve envelope'),
    ],
    quiz=[
        ('429 ne?', 'Too Many Requests'),
        ('KeyGenerator IP neden?', 'IP bazlı throttle'),
        ('Redis store neden?', 'Distributed counter'),
    ],
    odev='Authenticated user için user_id bazlı rate limit; anonymous için IP bazlı.',
    next_link='04-07-ttl-ve-invalidation-stratejileri.md',
    next_title='Ders 4.4.7 — TTL stratejileri',
))

LESSONS.append(dict(
    file='04-07-ttl-ve-invalidation-stratejileri.md',
    num='4.4.7',
    title='TTL ve invalidation stratejileri',
    level='🟡',
    sure='25 dk',
    prereq='4.4.6',
    nedir="**TTL** (Time To Live), cache key'in otomatik silinme süresidir. **Invalidation** veri değişince cache'i temizlemedir.\n\nStratejiler:\n- **TTL-only:** Basit; stale riski TTL kadar\n- **Write-through invalidation:** Update'te key sil\n- **Tag/pattern invalidation:** `taskflow:list:*` toplu sil",
    neden='Sonsuz TTL stale data; sıfır TTL cache faydasız yok. Doğru denge iş kuralına bağlı.',
    nasil='```go\nconst (\n    TaskDetailTTL = 5 * time.Minute\n    TaskListTTL   = 30 * time.Second\n)\n\nfunc (s *TaskService) invalidateTask(ctx context.Context, id int64) {\n    pipe := s.rdb.Pipeline()\n    pipe.Del(ctx, fmt.Sprintf("taskflow:task:%d", id))\n    pipe.Del(ctx, "taskflow:tasks:list:page:1") // basit invalidation\n    _, _ = pipe.Exec(ctx)\n}\n\n// Pattern delete (dikkatli — production\'da SCAN kullan)\nfunc (s *TaskService) invalidateAllLists(ctx context.Context) {\n    iter := s.rdb.Scan(ctx, 0, "taskflow:tasks:list:*", 100).Iterator()\n    for iter.Next(ctx) {\n        _ = s.rdb.Del(ctx, iter.Val()).Err()\n    }\n}\n```',
    dene='1. Task detail 5dk TTL; list 30s TTL ayarla.\n2. Task update → detail + list invalidate.\n3. TTL dolmadan update; eski veri dönmediğini doğrula.',
    hatalar=[
        ("KEYS * production'da", 'SCAN iterator kullan'),
        ('Invalidate unutulan write path', 'Tüm CUD operasyonlarında cache temizle'),
        ('Çok kısa TTL DB yükü', 'Hit rate ölç; tune et'),
        ('Cache stampede', 'Singleflight veya lock'),
    ],
    quiz=[
        ('TTL-only risk?', "Güncelleme TTL'e kadar gecikebilir"),
        ('Pipeline faydası?', 'Birden fazla Redis komutu tek round-trip'),
        ('Cache stampede?', 'Aynı key için eşzamanlı DB flood'),
    ],
    odev="Cache metrics: hit rate, miss rate logla. TTL ve invalidation stratejini README'de dokümante et.",
    next_link='05-01-kayit-register-parola-hash-bcrypt-argon2.md',
    next_title='Ders 4.5.1 — Kayıt ve bcrypt',
))


# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.5 — Auth (JWT, bcrypt, RBAC)
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='05-01-kayit-register-parola-hash-bcrypt-argon2.md',
    num='4.5.1',
    title='Kayıt (register) — parola hash (bcrypt/argon2)',
    level='🔴',
    sure='40 dk',
    prereq='4.4.7',
    nedir="Parola **asla düz metin** saklanmaz. **bcrypt** veya **argon2** ile hash'lenir.\n\nTaskFlow register akışı:\n1. Email + password al\n2. Validate\n3. bcrypt hash\n4. DB'ye password_hash kaydet",
    neden='DB sızıntısında düz parola felaket. bcrypt yavaş hash ile brute-force zorlaşır. argon2 modern alternatif (memory-hard).',
    nasil='```go\nimport "golang.org/x/crypto/bcrypt"\n\nconst bcryptCost = 12\n\nfunc HashPassword(password string) (string, error) {\n    b, err := bcrypt.GenerateFromPassword([]byte(password), bcryptCost)\n    return string(b), err\n}\n\nfunc CheckPassword(hash, password string) error {\n    return bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))\n}\n\n// internal/service/auth_service.go\nfunc (s *AuthService) Register(ctx context.Context, email, password, name string) (*User, error) {\n    if len(password) < 8 {\n        return nil, ErrWeakPassword\n    }\n    hash, err := HashPassword(password)\n    if err != nil {\n        return nil, err\n    }\n    return s.userRepo.Create(ctx, &User{Email: email, Name: name, PasswordHash: hash})\n}\n\n// Handler — password asla loglanmaz\nfunc (h *AuthHandler) Register(c fiber.Ctx) error {\n    var req struct {\n        Email    string `json:"email"`\n        Password string `json:"password"`\n        Name     string `json:"name"`\n    }\n    if err := c.Bind().Body(&req); err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")\n    }\n    user, err := h.svc.Register(c.Context(), req.Email, req.Password, req.Name)\n    if errors.Is(err, service.ErrEmailTaken) {\n        return fiber.NewError(fiber.StatusConflict, "email kullanımda")\n    }\n    return c.Status(fiber.StatusCreated).JSON(response.OK(sanitizeUser(user)))\n}\n```',
    dene="1. POST /v1/auth/register ile kullanıcı oluştur.\n2. DB'de password_hash bcrypt formatında mı?\n3. Aynı email → 409.",
    hatalar=[
        ("Parolayı DB'ye plain kaydetmek", 'bcrypt/argon2 hash'),
        ('Düşük bcrypt cost', 'En az 10-12'),
        ("Password response'da", 'Asla döndürme'),
        ('MD5/SHA1 ile parola hash', 'bcrypt veya argon2 kullan'),
    ],
    quiz=[
        ('bcrypt neden yavaş?', 'Brute-force maliyetini artırır'),
        ('Cost parametresi?', 'Work factor; yüksek = daha güvenli'),
        ('argon2 avantajı?', 'Memory-hard; GPU saldırısına direnç'),
    ],
    odev='Register + email unique + password policy (min 8, 1 rakam). Integration test: başarılı kayıt ve duplicate email.',
    next_link='05-02-giris-login-jwt-token-uretimi.md',
    next_title='Ders 4.5.2 — Login JWT',
))

LESSONS.append(dict(
    file='05-02-giris-login-jwt-token-uretimi.md',
    num='4.5.2',
    title='Giriş (login) — JWT token üretimi',
    level='🔴',
    sure='40 dk',
    prereq='4.5.1',
    nedir='**JWT** (JSON Web Token), imzalı token ile stateless kimlik doğrulama sağlar.\n\nTaskFlow login:\n1. Email + password doğrula\n2. Access JWT üret (kısa ömür: 15dk)\n3. `{ access_token, token_type: "Bearer", expires_in }` döndür',
    neden="Her istekte DB session lookup yavaş. JWT ile middleware sadece imzayı doğrular; microservice'e taşınabilir.",
    nasil='```go\nimport "github.com/golang-jwt/jwt/v5"\n\ntype Claims struct {\n    UserID int64  `json:"user_id"`\n    Role   string `json:"role"`\n    jwt.RegisteredClaims\n}\n\nfunc (s *AuthService) Login(ctx context.Context, email, password string) (string, error) {\n    user, err := s.userRepo.FindByEmail(ctx, email)\n    if err != nil {\n        return "", ErrInvalidCredentials\n    }\n    if err := CheckPassword(user.PasswordHash, password); err != nil {\n        return "", ErrInvalidCredentials\n    }\n    claims := Claims{\n        UserID: user.ID,\n        Role:   user.Role,\n        RegisteredClaims: jwt.RegisteredClaims{\n            ExpiresAt: jwt.NewNumericDate(time.Now().Add(15 * time.Minute)),\n            IssuedAt:  jwt.NewNumericDate(time.Now()),\n            Issuer:    "taskflow",\n        },\n    }\n    token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)\n    return token.SignedString([]byte(s.jwtSecret))\n}\n\n// Handler\nfunc (h *AuthHandler) Login(c fiber.Ctx) error {\n    // bind + validate\n    token, err := h.svc.Login(c.Context(), req.Email, req.Password)\n    if errors.Is(err, service.ErrInvalidCredentials) {\n        return fiber.NewError(fiber.StatusUnauthorized, "geçersiz kimlik bilgileri")\n    }\n    return c.JSON(fiber.Map{\n        "access_token": token,\n        "token_type":   "Bearer",\n        "expires_in":   900,\n    })\n}\n```',
    dene="1. Register → Login → token al.\n2. jwt.io'da payload decode et (secret verme!).\n3. Yanlış parola → 401.",
    hatalar=[
        ('JWT secret kısa/zayıf', '32+ karakter random'),
        ("Sensitive data JWT payload'da", 'Minimal claims'),
        ('Algorithm none attack', 'SigningMethodHS256 explicit'),
        ('Invalid credentials ayrımı', 'Generic mesaj; user enumeration önle'),
    ],
    quiz=[
        ('Bearer token nasıl gönderilir?', 'Authorization: Bearer <token>'),
        ('JWT imzası ne doğrular?', 'Token değiştirilmediğini'),
        ('expires_in birimi?', 'Saniye'),
    ],
    odev='Login endpoint + JWT middleware iskeleti. Postman collection: register, login, protected route.',
    next_link='05-03-token-yenileme-refresh-token.md',
    next_title='Ders 4.5.3 — Refresh token',
))

LESSONS.append(dict(
    file='05-03-token-yenileme-refresh-token.md',
    num='4.5.3',
    title='Token yenileme (refresh token)',
    level='🔴',
    sure='35 dk',
    prereq='4.5.2',
    nedir="**Access token** kısa ömürlü (15dk); **refresh token** uzun ömürlü (7 gün) ve sadece yeni access token almak için kullanılır.\n\nRefresh token Redis veya DB'de hash'li saklanır; revoke edilebilir.",
    neden='Uzun access token çalındığında uzun süre geçerli kalır. Kısa access + refresh dengesi güvenlik ve UX sağlar.',
    nasil='```go\nfunc (s *AuthService) Login(ctx context.Context, email, password string) (*TokenPair, error) {\n    // ... doğrulama\n    access, _ := s.signAccess(user)\n    refresh := generateSecureToken(32)\n    refreshHash := hashToken(refresh)\n\n    _ = s.rdb.Set(ctx,\n        fmt.Sprintf("taskflow:refresh:%s", refreshHash),\n        fmt.Sprintf("%d", user.ID),\n        7*24*time.Hour,\n    ).Err()\n\n    return &TokenPair{AccessToken: access, RefreshToken: refresh, ExpiresIn: 900}, nil\n}\n\nfunc (s *AuthService) Refresh(ctx context.Context, refreshToken string) (*TokenPair, error) {\n    hash := hashToken(refreshToken)\n    uid, err := s.rdb.Get(ctx, fmt.Sprintf("taskflow:refresh:%s", hash)).Result()\n    if err == redis.Nil {\n        return nil, ErrInvalidRefresh\n    }\n    user, _ := s.userRepo.GetByID(ctx, parseInt64(uid))\n    access, _ := s.signAccess(user)\n    return &TokenPair{AccessToken: access, ExpiresIn: 900}, nil\n}\n\n// POST /v1/auth/refresh { "refresh_token": "..." }\n```',
    dene='1. Login → access + refresh al.\n2. Access expire simüle (kısa TTL) veya bekle.\n3. POST /refresh ile yeni access al.',
    hatalar=[
        ("Refresh token'ı JWT payload'da sonsuz", 'Ayrı token; revoke edilebilir sakla'),
        ('Refresh rotation yok', "Her refresh'te yeni refresh ver (opsiyonel)"),
        ("Refresh'i localStorage (XSS)", 'HttpOnly cookie alternatif değerlendir'),
        ("Logout'ta refresh silmemek", "Redis'ten Del"),
    ],
    quiz=[
        ('Access vs refresh?', "Access API'ye; refresh yeni access için"),
        ('Refresh nerede saklanır?', "Redis/DB hash; client'ta opaque string"),
        ('Revoke nasıl?', 'Redis key sil'),
    ],
    odev='Refresh endpoint + logout (refresh invalidate). Token rotation implement et.',
    next_link='05-04-middleware-ile-route-koruma.md',
    next_title='Ders 4.5.4 — Auth middleware',
))

LESSONS.append(dict(
    file='05-04-middleware-ile-route-koruma.md',
    num='4.5.4',
    title='Middleware ile route koruma',
    level='🔴',
    sure='35 dk',
    prereq='4.5.3',
    nedir="**Auth middleware**, `Authorization: Bearer` header'dan JWT parse eder, doğrular ve user bilgisini `c.Locals` ile handler'a taşır.\n\nKorumalı route'lar bu middleware'den geçer.",
    neden="Her handler'da JWT parse tekrarı hatalı. Merkezi middleware tutarlı 401 ve claim extraction sağlar.",
    nasil='```go\n// internal/middleware/auth.go\nfunc JWTAuth(secret string) fiber.Handler {\n    return func(c fiber.Ctx) error {\n        auth := c.Get("Authorization")\n        if !strings.HasPrefix(auth, "Bearer ") {\n            return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")\n        }\n        tokenStr := strings.TrimPrefix(auth, "Bearer ")\n\n        claims := &Claims{}\n        token, err := jwt.ParseWithClaims(tokenStr, claims, func(t *jwt.Token) (interface{}, error) {\n            if t.Method != jwt.SigningMethodHS256 {\n                return nil, fmt.Errorf("unexpected method")\n            }\n            return []byte(secret), nil\n        })\n        if err != nil || !token.Valid {\n            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz token")\n        }\n\n        c.Locals("user_id", claims.UserID)\n        c.Locals("role", claims.Role)\n        return c.Next()\n    }\n}\n\n// router\nv1 := app.Group("/v1")\nauth := v1.Group("/auth")\nauth.Post("/login", authH.Login)\n\nprotected := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))\nprotected.Get("/tasks", taskH.List)\nprotected.Post("/tasks", taskH.Create)\n```',
    dene='1. Token olmadan GET /tasks → 401.\n2. Geçerli token → 200.\n3. Expired token → 401.',
    hatalar=[
        ("Secret'ı middleware'de hardcode", "Config'ten geçir"),
        ('Locals key tutarsız', 'user_id, role standart'),
        ("Public route'a middleware global", 'Route group ile scope'),
        ('Clock skew ignore', 'jwt.WithLeeway opsiyonel'),
    ],
    quiz=[
        ('Bearer prefix neden?', 'HTTP Authorization scheme standardı'),
        ('c.Locals ne taşır?', 'Request scope user_id, role'),
        ('Middleware sırası?', 'Auth, rate limit, handler öncesi'),
    ],
    odev='OptionalAuth middleware: token varsa parse et, yoksa devam. Public list + private detail senaryosu.',
    next_link='05-05-rol-tabanli-erisim-rbac-admin-user.md',
    next_title='Ders 4.5.5 — RBAC',
))

LESSONS.append(dict(
    file='05-05-rol-tabanli-erisim-rbac-admin-user.md',
    num='4.5.5',
    title='Rol tabanlı erişim (RBAC) — admin/user',
    level='🔴',
    sure='35 dk',
    prereq='4.5.4',
    nedir="**RBAC**, kullanıcı **rolüne** göre erişim kontrolü. TaskFlow rolleri: `admin`, `user`.\n\nAdmin: tüm task/user yönetimi. User: kendi task'ları.",
    neden='Her authenticated user her şeye erişmemeli. Rol middleware ile endpoint bazlı yetki netleşir.',
    nasil='```go\n// users.role kolonu: \'admin\' | \'user\'\n\nfunc RequireRole(roles ...string) fiber.Handler {\n    allowed := map[string]struct{}{}\n    for _, r := range roles {\n        allowed[r] = struct{}{}\n    }\n    return func(c fiber.Ctx) error {\n        role, _ := c.Locals("role").(string)\n        if _, ok := allowed[role]; !ok {\n            return fiber.NewError(fiber.StatusForbidden, "yetki yok")\n        }\n        return c.Next()\n    }\n}\n\nadmin := v1.Group("", middleware.JWTAuth(cfg.JWTSecret), middleware.RequireRole("admin"))\nadmin.Get("/users", userH.List)\nadmin.Delete("/users/:id", userH.Delete)\n\nuser := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))\nuser.Get("/tasks", taskH.ListMine)\nuser.Post("/tasks", taskH.Create)\n```',
    dene="1. User token ile DELETE /users → 403.\n2. Admin token → 200/204.\n3. JWT claim'de role doğru mu kontrol et.",
    hatalar=[
        ("Rol client'tan güvenmek", 'JWT imzalı claim veya DB'),
        ('Tek mega-admin rolü', 'İleride granular permission'),
        ('403 vs 401 karışıklığı', 'Auth yok 401; rol yetersiz 403'),
        ('Default role belirsiz', "Register'da user varsayılan"),
    ],
    quiz=[
        ('401 vs 403?', '401 kimlik yok; 403 rol yetkisiz'),
        ('Rol nerede saklanır?', 'users.role + JWT claim'),
        ('RequireRole nasıl çalışır?', 'Locals role whitelist kontrol'),
    ],
    odev="Seed admin kullanıcı; admin panel route'ları RBAC ile koru. Test: user vs admin matrix.",
    next_link='05-06-kaynak-bazli-yetkilendirme.md',
    next_title='Ders 4.5.6 — Kaynak bazlı yetki',
))

LESSONS.append(dict(
    file='05-06-kaynak-bazli-yetkilendirme.md',
    num='4.5.6',
    title='Kaynak bazlı yetkilendirme',
    level='🔴',
    sure='35 dk',
    prereq='4.5.5',
    nedir="**Kaynak bazlı yetki:** Sadece rol değil, **kaynağın sahibi** kontrol edilir.\n\nTaskFlow: user yalnızca `assignee_id = kendi id` veya `creator_id = kendi id` task'ı güncelleyebilir. Admin hepsini.",
    neden="RBAC alone yetmez: user A, user B'nin task'ını değiştirmemeli. Ownership service katmanında doğrulanır.",
    nasil='```go\nfunc (s *TaskService) Update(ctx context.Context, actorID int64, role string, taskID int64, title string) (*Task, error) {\n    task, err := s.repo.GetByID(ctx, taskID)\n    if err != nil {\n        return nil, err\n    }\n    if role != "admin" && task.AssigneeID != actorID && task.CreatorID != actorID {\n        return nil, ErrForbidden\n    }\n    return s.repo.Update(ctx, taskID, title)\n}\n\nfunc (h *TaskHandler) Update(c fiber.Ctx) error {\n    userID := c.Locals("user_id").(int64)\n    role := c.Locals("role").(string)\n    id, _ := c.ParamsInt("id")\n    // bind req\n    task, err := h.svc.Update(c.Context(), userID, role, int64(id), req.Title)\n    if errors.Is(err, service.ErrForbidden) {\n        return fiber.NewError(fiber.StatusForbidden, "bu göreve erişim yok")\n    }\n    return c.JSON(response.OK(task))\n}\n```',
    dene="1. User A task oluştur.\n2. User B token ile A'nın task'ını PATCH → 403.\n3. Admin token → 200.",
    hatalar=[
        ("Yetkiyi sadece handler'da", "Service'te de doğrula (defense in depth)"),
        ('IDOR açığı', 'Her kaynak erişiminde ownership check'),
        ('Admin bypass unutmak', 'Role admin ise skip ownership'),
        ('assignee null edge case', 'Creator veya public policy tanımla'),
    ],
    quiz=[
        ('IDOR ne?', 'Insecure Direct Object Reference — başkasının kaynağına erişim'),
        ('Ownership nerede kontrol?', "Service katmanı (handler'a ek olarak)"),
        ('Admin bypass?', 'role==admin ise ownership atla'),
    ],
    odev='Task delete için ownership + admin policy. Property-based test: random user/task kombinasyonları.',
    next_link='05-07-api-key-yonetimi.md',
    next_title='Ders 4.5.7 — API key',
))

LESSONS.append(dict(
    file='05-07-api-key-yonetimi.md',
    num='4.5.7',
    title='API key yönetimi',
    level='🔴',
    sure='30 dk',
    prereq='4.5.6',
    nedir="**API key**, makine-makine (M2M) entegrasyon için alternatif kimlik doğrulama. TaskFlow webhook veya CI entegrasyonu için `X-API-Key` header.\n\nKey DB'de hash'li saklanır; plain key yalnızca oluşturulduğunda bir kez gösterilir.",
    neden='JWT kullanıcı oturumu içindir; uzun ömürlü servis hesabı için API key daha uygun. Revoke ve scope yönetilebilir.',
    nasil='```sql\nCREATE TABLE api_keys (\n    id BIGSERIAL PRIMARY KEY,\n    user_id BIGINT REFERENCES users(id),\n    key_hash TEXT NOT NULL,\n    name TEXT NOT NULL,\n    scopes TEXT[] DEFAULT \'{}\',\n    expires_at TIMESTAMPTZ,\n    created_at TIMESTAMPTZ DEFAULT NOW()\n);\n```\n\n```go\nfunc APIKeyAuth(repo APIKeyRepository) fiber.Handler {\n    return func(c fiber.Ctx) error {\n        key := c.Get("X-API-Key")\n        if key == "" {\n            return c.Next() // veya 401 — policy\n        }\n        hash := sha256Hex(key)\n        ak, err := repo.FindByHash(c.Context(), hash)\n        if err != nil || (ak.ExpiresAt != nil && ak.ExpiresAt.Before(time.Now())) {\n            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz api key")\n        }\n        c.Locals("user_id", ak.UserID)\n        c.Locals("scopes", ak.Scopes)\n        return c.Next()\n    }\n}\n```',
    dene='1. Admin panelden API key oluştur.\n2. X-API-Key ile protected endpoint çağır.\n3. Key revoke sonrası 401.',
    hatalar=[
        ('API key plain DB', 'SHA-256 hash sakla'),
        ("Key'i loglamak", 'Asla loglama'),
        ('Scope kontrolü yok', 'scopes array ile endpoint eşle'),
        ('Rotation politikası yok', 'Expires_at + yenileme'),
    ],
    quiz=[
        ('API key vs JWT?', 'Key M2M uzun ömür; JWT kullanıcı oturumu'),
        ('Key hash neden?', 'DB sızıntısında key kullanılamaz'),
        ('scopes ne?', "Key'in erişebildiği işlem kümesi"),
    ],
    odev='API key CRUD (admin): oluştur, listele, revoke. Scope: tasks:read, tasks:write.',
    next_link='05-08-oauth2-temelleri-opsiyonel.md',
    next_title='Ders 4.5.8 — OAuth2',
))

LESSONS.append(dict(
    file='05-08-oauth2-temelleri-opsiyonel.md',
    num='4.5.8',
    title='OAuth2 temelleri (opsiyonel)',
    level='🔴',
    sure='40 dk',
    prereq='4.5.7',
    nedir='**OAuth2**, kullanıcının parolasını üçüncü tarafa vermeden yetki devri sağlar. "Google ile giriş" TaskFlow\'da OAuth2 authorization code flow ile yapılır.\n\nRoller: Resource Owner (user), Client (TaskFlow), Authorization Server (Google), Resource Server (Google API).',
    neden='Kendi auth + sosyal login birlikte olabilir. OAuth2 standardı güvenli redirect ve token exchange tanımlar.',
    nasil='```go\n// Redirect kullanıcıyı Google\'a\napp.Get("/v1/auth/google", func(c fiber.Ctx) error {\n    url := oauthConfig.AuthCodeURL(state, oauth2.AccessTypeOffline)\n    return c.Redirect().To(url)\n})\n\n// Callback\napp.Get("/v1/auth/google/callback", func(c fiber.Ctx) error {\n    if c.Query("state") != expectedState {\n        return fiber.NewError(fiber.StatusBadRequest, "invalid state")\n    }\n    code := c.Query("code")\n    token, err := oauthConfig.Exchange(c.Context(), code)\n    if err != nil {\n        return err\n    }\n    // token.AccessToken ile user info al; local user oluştur/bul\n    user, _ := fetchGoogleProfile(token.AccessToken)\n    jwt, _ := authSvc.IssueForUser(user)\n    return c.JSON(fiber.Map{"access_token": jwt})\n})\n```\n\n`golang.org/x/oauth2` paketi kullanılır.',
    dene="1. Google Cloud OAuth client oluştur.\n2. Login redirect flow'u dene.\n3. state parametresi CSRF korumasını doğrula.",
    hatalar=[
        ('state parametresi yok', 'CSRF koruması zorunlu'),
        ("Client secret frontend'de", 'Secret sadece backend'),
        ('Redirect URI mismatch', "Google console'da exact URI"),
        ("OAuth token'ı JWT sanmak", 'Exchange sonrası kendi JWT üret'),
    ],
    quiz=[
        ('Authorization code flow?', 'Code al → backend exchange → token'),
        ('state neden?', 'CSRF koruması'),
        ('TaskFlow neden kendi JWT üretir?', "Unified auth tüm client'lar için"),
    ],
    odev='Google OAuth mock veya sandbox ile login. Local user link: google_sub kolonu.',
    next_link='06-01-multipart-upload-c-bind-ile-dosya.md',
    next_title='Ders 4.6.1 — Multipart upload',
))


# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.6 — File Upload / S3
# ═══════════════════════════════════════════════════════════════════

LESSONS.append(dict(
    file='06-01-multipart-upload-c-bind-ile-dosya.md',
    num='4.6.1',
    title='Multipart upload — c.Bind() ile dosya',
    level='🟡',
    sure='30 dk',
    prereq='4.5.8',
    nedir="**Multipart form**, dosya + metadata birlikte gönderilir. Fiber v3 `c.Bind().Form()` veya `c.FormFile()` ile dosya alınır.\n\nTaskFlow: task'a ek dosya (attachment) yükleme.",
    neden='JSON ile binary dosya verimsiz (base64 şişer). Multipart standart upload yöntemidir.',
    nasil='```go\ntype UploadAttachmentRequest struct {\n    TaskID int64               `form:"task_id"`\n    File   *multipart.FileHeader `form:"file"`\n}\n\nfunc (h *AttachmentHandler) Upload(c fiber.Ctx) error {\n    file, err := c.FormFile("file")\n    if err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")\n    }\n    taskID, err := c.FormInt("task_id")\n    if err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "task_id gerekli")\n    }\n\n    f, err := file.Open()\n    if err != nil {\n        return err\n    }\n    defer f.Close()\n\n    path, err := h.svc.Save(c.Context(), taskID, file.Filename, f, file.Size)\n    if err != nil {\n        return err\n    }\n    return c.Status(fiber.StatusCreated).JSON(response.OK(fiber.Map{\n        "path": path, "filename": file.Filename, "size": file.Size,\n    }))\n}\n```\n\ncurl:\n```bash\ncurl -X POST http://localhost:3000/v1/attachments   -H "Authorization: Bearer $TOKEN"   -F "task_id=1"   -F "file=@./rapor.pdf"\n```',
    dene="1. curl -F ile PDF yükle.\n2. Response'da path ve size gör.\n3. file olmadan POST → 400.",
    hatalar=[
        ('Dosyayı belleğe tamamen okumak', 'Stream kullan; io.Copy'),
        ('Form field adı tutarsız', 'API dokümantasyonunda belirt'),
        ('Open() defer Close unutmak', 'defer f.Close()'),
        ('Auth middleware unutmak', 'Upload korumalı route'),
    ],
    quiz=[
        ('multipart/form-data ne?', 'Binary + field birlikte taşıyan encoding'),
        ('FormFile vs Bind?', 'FormFile doğrudan; Bind struct mapping'),
        ('FileHeader.Size?', 'Client bildirimi; güven için limit kontrol'),
    ],
    odev="Attachment upload endpoint: metadata DB'ye, dosya geçici diske. List attachments by task_id.",
    next_link='06-02-dosya-boyutu-limiti.md',
    next_title='Ders 4.6.2 — Dosya boyutu limiti',
))

LESSONS.append(dict(
    file='06-02-dosya-boyutu-limiti.md',
    num='4.6.2',
    title='Dosya boyutu limiti',
    level='🟡',
    sure='20 dk',
    prereq='4.6.1',
    nedir='Upload boyutu sınırlandırılmazsa disk/bellek tükenir. Fiber `BodyLimit` ve handler seviyesi kontrol.\n\nTaskFlow: max 10 MB attachment.',
    neden="DoS: devasa dosya upload. Limit hem Fiber config hem handler'da enforce edilmeli.",
    nasil='```go\napp := fiber.New(fiber.Config{\n    BodyLimit: 10 * 1024 * 1024, // 10 MB global\n})\n\nconst maxAttachmentSize = 10 * 1024 * 1024\n\nfunc (h *AttachmentHandler) Upload(c fiber.Ctx) error {\n    file, err := c.FormFile("file")\n    if err != nil {\n        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")\n    }\n    if file.Size > maxAttachmentSize {\n        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya 10MB\'dan büyük")\n    }\n    // stream okurken de limit:\n    lr := io.LimitReader(src, maxAttachmentSize+1)\n    n, err := io.Copy(dst, lr)\n    if n > maxAttachmentSize {\n        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya çok büyük")\n    }\n    // ...\n}\n```',
    dene='1. 1MB dosya → 201.\n2. 15MB dosya → 413.\n3. BodyLimit ve handler limit tutarlı mı?',
    hatalar=[
        ('Sadece Content-Length güvenmek', 'Stream okurken LimitReader'),
        ('Limit çok yüksek', 'İş gereksinimine göre'),
        ('413 mesajı belirsiz', 'Max boyutu mesajda söyle'),
        ('Global limit upload için düşük', 'Route bazlı farklı limit zor'),
    ],
    quiz=[
        ('413 status?', 'Request Entity Too Large'),
        ('BodyLimit ne?', 'Fiber global request body sınırı'),
        ('LimitReader neden?', 'Stream sırasında boyut aşımını yakala'),
    ],
    odev="Config'ten MAX_UPLOAD_MB oku; limit middleware veya handler'da uygula.",
    next_link='06-03-mime-type-dogrulama.md',
    next_title='Ders 4.6.3 — MIME doğrulama',
))

LESSONS.append(dict(
    file='06-03-mime-type-dogrulama.md',
    num='4.6.3',
    title='MIME type doğrulama',
    level='🟡',
    sure='25 dk',
    prereq='4.6.2',
    nedir='**MIME type**, dosya içeriğinin türünü belirtir. Sadece uzantıya güvenilmez — `malware.exe` → `malware.pdf` rename saldırısı.\n\nTaskFlow: sadece `image/*`, `application/pdf` kabul.',
    neden='Kötü amaçlı dosya upload güvenlik açığı. Magic byte sniffing gerçek türü tespit eder.',
    nasil='```go\nimport "github.com/gabriel-vasile/mimetype"\n\nvar allowedMimes = map[string]struct{}{\n    "image/jpeg": {},\n    "image/png":  {},\n    "application/pdf": {},\n}\n\nfunc validateFile(r io.Reader, filename string) ([]byte, string, error) {\n    buf, err := io.ReadAll(io.LimitReader(r, 512)) // sniff için ilk bytes\n    if err != nil {\n        return nil, "", err\n    }\n    mime := mimetype.Detect(buf)\n    if _, ok := allowedMimes[mime.String()]; !ok {\n        return nil, "", fmt.Errorf("desteklenmeyen dosya türü: %s", mime.String())\n    }\n    return buf, mime.String(), nil\n}\n\nfunc (h *AttachmentHandler) Upload(c fiber.Ctx) error {\n    file, _ := c.FormFile("file")\n    f, _ := file.Open()\n    defer f.Close()\n    buf, mime, err := validateFile(f, file.Filename)\n    if err != nil {\n        return fiber.NewError(fiber.StatusUnsupportedMediaType, err.Error())\n    }\n    // buf + kalan stream ile kaydet\n}\n```',
    dene='1. PDF upload → 201.\n2. .pdf uzantılı text dosyası → 415.\n3. PNG upload → 201.',
    hatalar=[
        ('Sadece Header Content-Type', 'Client yalan söyleyebilir'),
        ('Sadece uzantı kontrolü', 'Magic byte sniff'),
        ('Tüm image/* wildcard', 'Explicit whitelist'),
        ('Sniff sonrası stream kaybı', "buf'ı birleştir veya TeeReader"),
    ],
    quiz=[
        ('Magic byte ne?', 'Dosya başındaki imza (PDF: %PDF)'),
        ('415 status?', 'Unsupported Media Type'),
        ('mimetype.Detect ne yapar?', 'İçerikten MIME tahmin eder'),
    ],
    odev="Allowed mime list config'ten gelsin. Unit test: fake pdf, real pdf, exe-rename.",
    next_link='06-04-guvenli-dosya-adi-path-traversal-korumasi.md',
    next_title='Ders 4.6.4 — Path traversal',
))

LESSONS.append(dict(
    file='06-04-guvenli-dosya-adi-path-traversal-korumasi.md',
    num='4.6.4',
    title='Güvenli dosya adı (path traversal koruması)',
    level='🟡',
    sure='25 dk',
    prereq='4.6.3',
    nedir='**Path traversal:** Saldırgan `../../../etc/passwd` gibi dosya adı ile sistem dosyasına yazmaya çalışır.\n\nGüvenli ad: UUID + orijinal uzantı veya sanitize edilmiş basename.',
    neden="Kullanıcı controlled filename doğrudan path'e konursa arbitrary write açığı oluşur.",
    nasil='```go\nimport (\n    "path/filepath"\n    "github.com/google/uuid"\n)\n\nfunc safeFilename(original string) string {\n    ext := filepath.Ext(original)\n    ext = strings.ToLower(ext)\n    allowedExt := map[string]struct{}{".pdf": {}, ".png": {}, ".jpg": {}, ".jpeg": {}}\n    if _, ok := allowedExt[ext]; !ok {\n        ext = ".bin"\n    }\n    return uuid.New().String() + ext\n}\n\nfunc (s *AttachmentService) Save(ctx context.Context, taskID int64, original string, r io.Reader) (string, error) {\n    // Path traversal önleme\n    clean := filepath.Base(original) // ../../../x → x\n    if strings.Contains(clean, "..") {\n        return "", errors.New("geçersiz dosya adı")\n    }\n    name := safeFilename(clean)\n    dest := filepath.Join(s.uploadDir, fmt.Sprintf("task-%d", taskID), name)\n\n    // dest uploadDir içinde mi?\n    absDest, _ := filepath.Abs(dest)\n    absRoot, _ := filepath.Abs(s.uploadDir)\n    if !strings.HasPrefix(absDest, absRoot+string(os.PathSeparator)) {\n        return "", errors.New("path traversal engellendi")\n    }\n    // os.MkdirAll + io.Copy\n    return dest, nil\n}\n```',
    dene='1. Normal dosya adı → UUID.ext kayıt.\n2. `../../etc/passwd` filename → hata.\n3. Kaydedilen path uploadDir altında mı kontrol et.',
    hatalar=[
        ("Kullanıcı filename'i path olarak kullanmak", 'UUID + whitelist ext'),
        ('filepath.Join yeter sanmak', 'Abs + prefix kontrol'),
        ('uploadDir relative belirsiz', 'Absolute path config'),
        ("Orijinal adı DB'de saklamamak", 'display_name ayrı kolon'),
    ],
    quiz=[
        ('Path traversal nedir?', 'Dizin dışına çıkmak için .. kullanımı'),
        ('filepath.Base ne?', 'Son path segmentini alır'),
        ('UUID filename faydası?', 'Tahmin edilemez; çakışma yok'),
    ],
    odev='Attachment tablosu: stored_name (uuid), original_name, mime, size. Download original_name ile Content-Disposition.',
    next_link='06-05-s3-minio-ile-dosya-depolama.md',
    next_title='Ders 4.6.5 — S3/MinIO',
))

LESSONS.append(dict(
    file='06-05-s3-minio-ile-dosya-depolama.md',
    num='4.6.5',
    title='S3/MinIO ile dosya depolama',
    level='🟡',
    sure='35 dk',
    prereq='4.6.4',
    nedir="**S3** (AWS) ve **MinIO** (S3 uyumlu self-hosted) object storage'dır. TaskFlow production'da dosyaları disk yerine bucket'ta saklar.\n\n```\ns3://taskflow-attachments/task-42/uuid.pdf\n```",
    neden="Local disk pod'lar arası paylaşılmaz; Kubernetes'te ephemeral. S3 ölçeklenebilir, yedekli, CDN entegrasyonu kolay.",
    nasil='docker-compose MinIO:\n```yaml\n  minio:\n    image: minio/minio\n    command: server /data --console-address ":9001"\n    ports:\n      - "9000:9000"\n      - "9001:9001"\n    environment:\n      MINIO_ROOT_USER: minioadmin\n      MINIO_ROOT_PASSWORD: minioadmin\n```\n\nGo AWS SDK v2:\n```go\nimport "github.com/aws/aws-sdk-go-v2/service/s3"\n\nfunc (s *S3Storage) Put(ctx context.Context, key string, r io.Reader, size int64, contentType string) error {\n    _, err := s.client.PutObject(ctx, &s3.PutObjectInput{\n        Bucket:        aws.String(s.bucket),\n        Key:           aws.String(key),\n        Body:          r,\n        ContentLength: aws.Int64(size),\n        ContentType:   aws.String(contentType),\n    })\n    return err\n}\n\nfunc (s *S3Storage) PresignedGet(ctx context.Context, key string, expiry time.Duration) (string, error) {\n    ps := s3.NewPresignClient(s.client)\n    req, err := ps.PresignGetObject(ctx, &s3.GetObjectInput{\n        Bucket: aws.String(s.bucket),\n        Key:    aws.String(key),\n    }, s3.WithPresignExpires(expiry))\n    return req.URL, err\n}\n```',
    dene='1. MinIO docker başlat; bucket oluştur.\n2. Upload → S3 key dönsün.\n3. Presigned URL ile tarayıcıdan indir.',
    hatalar=[
        ('Bucket public ACL', 'Private bucket + presigned URL'),
        ('Credential hardcode', 'Env / IAM role'),
        ('Aynı key overwrite', 'UUID key kullan'),
        ("Local dev'de S3 zorunlu", 'Interface ile local/S3 swap'),
    ],
    quiz=[
        ('MinIO ne?', 'S3 uyumlu self-hosted object storage'),
        ('Presigned URL?', 'Geçici imzalı indirme linki'),
        ('PutObject key?', 'Bucket içinde dosya yolu'),
    ],
    odev='Storage interface: LocalStorage + S3Storage. Config STORAGE=local|s3 ile seç. MinIO integration test.',
    next_link='06-06-sendfile-ile-dosya-sunumu.md',
    next_title='Ders 4.6.6 — SendFile',
))

LESSONS.append(dict(
    file='06-06-sendfile-ile-dosya-sunumu.md',
    num='4.6.6',
    title='SendFile ile dosya sunumu',
    level='🟡',
    sure='25 dk',
    prereq='4.6.5',
    nedir="**SendFile**, dosyayı HTTP yanıt gövdesi olarak verimli stream eder. Fiber `c.SendFile()` veya `c.Download()` kullanır.\n\nTaskFlow: attachment indirme endpoint'i.",
    neden="Dosyayı belleğe okuyup JSON'a koymak büyük dosyada bellek patlatır. SendFile kernel seviyesinde zero-copy benzeri verimlilik sağlar.",
    nasil='```go\nfunc (h *AttachmentHandler) Download(c fiber.Ctx) error {\n    id, _ := c.ParamsInt("id")\n    att, err := h.svc.GetByID(c.Context(), int64(id))\n    if err != nil {\n        return fiber.NewError(fiber.StatusNotFound, "ek bulunamadı")\n    }\n    // yetki kontrolü\n    if err := h.svc.CanAccess(c.Context(), att, c.Locals("user_id").(int64)); err != nil {\n        return fiber.NewError(fiber.StatusForbidden, "erişim yok")\n    }\n\n    if h.storage.IsLocal() {\n        c.Set("Content-Disposition", fmt.Sprintf(`attachment; filename="%s"`, att.OriginalName))\n        c.Set("Content-Type", att.MimeType)\n        return c.SendFile(att.LocalPath)\n    }\n    // S3: redirect presigned URL\n    url, err := h.storage.PresignedGet(c.Context(), att.S3Key, 15*time.Minute)\n    if err != nil {\n        return err\n    }\n    return c.Redirect().To(url)\n}\n```\n\nCache header (public static):\n```go\nc.Set("Cache-Control", "private, max-age=3600")\n```',
    dene='1. Upload sonrası GET /attachments/:id/download.\n2. Content-Disposition ile dosya adı doğru mu?\n3. S3 modunda presigned redirect çalışıyor mu?',
    hatalar=[
        ("Path traversal download'da", "DB'deki path/key güvenilir kaynak"),
        ('Auth bypass download', 'Her indirmede yetki kontrol'),
        ('Content-Type yanlış', "DB'deki mime kullan"),
        ('Büyük dosyada belleğe okuma', 'SendFile/stream kullan'),
    ],
    quiz=[
        ('SendFile vs io.ReadAll?', 'SendFile stream; bellek verimli'),
        ('Content-Disposition attachment?', 'Tarayıcı indirme tetikler'),
        ("S3'te neden redirect?", 'Backend bandwidth tasarrufu'),
    ],
    odev='Download endpoint tamamla: local + S3 modu, auth, mime, filename. E2E test: upload → download → hash karşılaştır.',
    next_link=None,
    next_title=None,
))
