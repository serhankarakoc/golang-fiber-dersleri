# -*- coding: utf-8 -*-
"""Bölüm 4 — 4.1.4'ten 4.6.6'ya kalan 54 ders."""
from __future__ import annotations

REMAINING: list[dict] = []

def L(**kw):  # noqa: E741
    REMAINING.append(kw)

# ── 4.1.4 ──
L(
    file="01-04-internal-disa-kapali-paketler.md", num="4.1.4",
    title="internal/ — dışa kapalı paketler", level="🟡", sure="25 dk", prereq="4.1.3",
    nedir="""Go'da `internal/` klasörü, **yalnızca aynı modül ağacı içinden** import edilebilen paketler barındırır.

**Benzetme:** Şirket içi telefon rehberi — dışarıdan arayan numarayı bulamaz.

```
taskflow/internal/handler/  → sadece taskflow modülü import eder
taskflow/pkg/response/      → dış projeler de import edebilir
```

Go derleyicisi `internal` segmentini görünce import yolunu kısıtlar; bu bir **dil kuralıdır**.""",
    neden="""TaskFlow'un handler ve repository kodunu dışarı açarsan API sözleşmesi olmadan başka projeler bağımlı olur. `internal/` ile uygulama çekirdeğini korursun; paylaşılacak minimum kod `pkg/` altında kalır.""",
    nasil="""```go
// internal/service/task_service.go
package service

import "github.com/you/taskflow/internal/repository"

type TaskService struct { repo repository.TaskRepository }

func NewTaskService(r repository.TaskRepository) *TaskService {
    return &TaskService{repo: r}
}
```

Dış modülden import **derleme hatası** verir:
```go
import "github.com/you/taskflow/internal/service" // not allowed
```

Paylaşılacak kod `pkg/response` altında:
```go
package response

type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
}
```""",
    dene="""1. `internal/handler` oluştur; `go build ./...` çalıştır.
2. Dış modülden `internal/` import etmeyi dene; hatayı oku.
3. Ortak JSON tipini `pkg/response` altına taşı.""",
    hatalar=[
        ("Tüm kodu pkg/ altına koymak", "Uygulama çekirdeği internal/, paylaşılan API pkg/"),
        ("internal/ ismini yanlış yerde kullanmak", "Yol .../internal/... şeklinde olmalı"),
        ("internal'da gereksiz export", "Export edilen fonksiyonları bilinçli seç"),
        ("Testlerin internal'a erişemeyeceğini sanmak", "Aynı modül içi testler erişir"),
    ],
    quiz=[
        ("internal/ paketini kim import edebilir?", "Yalnızca aynı modül ağacındaki paketler"),
        ("pkg/ ile internal/ farkı?", "pkg dışa açık; internal modül içine kapalı"),
        ("Bu kuralı kim uygular?", "Go derleyicisi build zamanında"),
    ],
    odev="""TaskFlow'da `internal/auth` oluştur; JWT doğrulama burada kalsın. README'de hangi paketin neden dışarı açık olduğunu açıkla.""",
    next_link="01-05-pkg-paylasilabilir-paketler.md",
    next_title="Ders 4.1.5 — pkg/",
)

# ── 4.1.5 ──
L(
    file="01-05-pkg-paylasilabilir-paketler.md", num="4.1.5",
    title="pkg/ — paylaşılabilir paketler", level="🟡", sure="25 dk", prereq="4.1.4",
    nedir="""`pkg/` klasörü **başka projelerin import edebileceği** stabil Go paketlerini barındırır.

TaskFlow örneği: `pkg/response` (API zarfı), `pkg/pagination` (sayfalama meta).

**Kural:** pkg altındaki her export bir kütüphane sözleşmesidir.""",
    neden="""Gerçekten tekrar kullanılan, HTTP'den bağımsız yardımcılar pkg'de olmalı — TaskFlow CLI aracı da aynı pagination struct'ını kullanabilir. Handler'a özel kod pkg'e taşınmamalı.""",
    nasil="""```go
// pkg/response/envelope.go
package response

type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
    Error   *ErrorBody  `json:"error,omitempty"`
}

func OK(data interface{}) Envelope {
    return Envelope{Success: true, Data: data}
}
```

Handler kullanımı:
```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    task, err := h.svc.GetByID(c.Context(), id)
    if err != nil {
        return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")
    }
    return c.JSON(response.OK(task))
}
```""",
    dene="""1. `pkg/response` ve `pkg/pagination` oluştur.
2. Task list endpoint'inde `response.OK` + Meta döndür.
3. `go doc github.com/you/taskflow/pkg/response` ile dokümantasyonu kontrol et.""",
    hatalar=[
        ("İş kuralını pkg'e koymak", "Service katmanında kalmalı"),
        ("pkg'de Fiber bağımlılığı", "Mümkünse stdlib; HTTP tipi handler'da"),
        ("Her helper için pkg açmak", "Gerçekten paylaşılacaksa kullan"),
        ("Breaking change'i semver'siz yapmak", "Dışarı açık API'de uyumluluk koru"),
    ],
    quiz=[
        ("pkg/ ne zaman kullanılır?", "Başka modüllerin import etmesi gereken stabil kod için"),
        ("response.Envelope neden handler dışında?", "CLI ve worker da aynı formatı kullanabilir"),
        ("pkg'de Fiber import etmek neden kötü?", "Bağımlılığı gereksiz yere yayar"),
    ],
    odev="""`pkg/httperr` oluştur: HTTP status + business code eşlemesi. ErrorHandler bu paketi kullansın.""",
    next_link="01-06-konfigurasyon-env-env-config-struct-validation.md",
    next_title="Ders 4.1.6 — Konfigürasyon",
)

# ── 4.1.6 ──
L(
    file="01-06-konfigurasyon-env-env-config-struct-validation.md", num="4.1.6",
    title="Konfigürasyon: env, .env, config struct, validation", level="🟡", sure="30 dk", prereq="4.1.5",
    nedir="""Konfigürasyon, uygulamanın **ortam değişkenlerinden** okunan ayarlarıdır: port, DB URL, JWT secret.

**Benzetme:** Arabanın gösterge paneli — motor (kod) aynı, ayarlar (env) ortama göre değişir.

TaskFlow `Config` struct'ı tüm ayarları tek yerde toplar ve başlangıçta doğrular.""",
    neden="""Secret'ları koda gömersen git geçmişinde kalır. Her ortamda (dev/staging/prod) farklı değer gerekir. Config struct ile eksik değişkeni uygulama başlamadan yakalarsın.""",
    nasil="""```go
// internal/config/config.go
package config

import (
    "errors"
    "os"

    "github.com/joho/godotenv"
)

type Config struct {
    Port        string
    DatabaseURL string
    RedisURL    string
    JWTSecret   string
}

func Load() (*Config, error) {
    _ = godotenv.Load() // .env varsa oku
    cfg := &Config{
        Port:        getenv("APP_PORT", "3000"),
        DatabaseURL: os.Getenv("DATABASE_URL"),
        RedisURL:    os.Getenv("REDIS_URL"),
        JWTSecret:   os.Getenv("JWT_SECRET"),
    }
    if cfg.DatabaseURL == "" {
        return nil, errors.New("DATABASE_URL zorunlu")
    }
    if len(cfg.JWTSecret) < 32 {
        return nil, errors.New("JWT_SECRET en az 32 karakter")
    }
    return cfg, nil
}

func getenv(k, def string) string {
    if v := os.Getenv(k); v != "" {
        return v
    }
    return def
}
```

`.env.example`:
```env
APP_PORT=3000
DATABASE_URL=postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=degistir-bunu-en-az-32-karakter-olmalı
```""",
    dene="""1. `internal/config` paketini yaz.
2. `.env.example` oluştur; gerçek `.env` gitignore'da kalsın.
3. `JWT_SECRET` kısa vererek validation hatasını gör.
4. `go run ./cmd/api` ile doğru config'te başladığını doğrula.""",
    hatalar=[
        ("Secret'ı koda hardcode", "Ortam değişkeni veya secret manager kullan"),
        (".env'i git'e commit", "Sadece .env.example commit et"),
        ("Config doğrulamasını atlamak", "Başlangıçta zorunlu alanları kontrol et"),
        ("Her yerde os.Getenv çağırmak", "Tek Config struct'tan oku"),
    ],
    quiz=[
        ("Config struct neden tek yerde?", "Tüm ayarları merkezi yönetmek ve doğrulamak için"),
        ("godotenv ne yapar?", "Geliştirmede .env dosyasını ortam değişkenine yükler"),
        ("JWT_SECRET neden 32+ karakter?", "Brute-force ve zayıf anahtar riskini azaltır"),
    ],
    odev="""Config'e `LogLevel` ve `Environment` (dev/prod) ekle. Prod'da debug log kapalı olsun.""",
    next_link="01-07-dependency-injection-manuel-wiring.md",
    next_title="Ders 4.1.7 — Dependency injection",
)

# ── 4.1.7 ──
L(
    file="01-07-dependency-injection-manuel-wiring.md", num="4.1.7",
    title="Dependency injection — manuel wiring", level="🟡", sure="30 dk", prereq="4.1.6",
    nedir="""**Dependency Injection (DI)**, bir bileşenin ihtiyaç duyduğu bağımlılıkların **dışarıdan verilmesi**dir.

TaskFlow'da `TaskService`, `TaskRepository` arayüzünü constructor'da alır — somut PostgreSQL repo'sunu kendisi oluşturmaz.

**Benzetme:** Şef mutfağa malzemeyi kendisi yetiştirmez; tedarikçiden (main.go) alır.""",
    neden="""Service doğrudan `pgxpool` oluşturursa unit testte gerçek DB gerekir. Arayüz + constructor injection ile mock repository enjekte edilir. `main.go` tüm grafiği bir araya getirir (composition root).""",
    nasil="""```go
// internal/repository/task_repo.go
type TaskRepository interface {
    Insert(ctx context.Context, title string) (*Task, error)
    GetByID(ctx context.Context, id int64) (*Task, error)
}

// internal/service/task_service.go
type TaskService struct { repo repository.TaskRepository }

func NewTaskService(repo repository.TaskRepository) *TaskService {
    return &TaskService{repo: repo}
}

// cmd/api/main.go — composition root
func main() {
    pool, _ := pgxpool.New(ctx, cfg.DatabaseURL)
    taskRepo := repository.NewPostgresTaskRepo(pool)
    taskSvc := service.NewTaskService(taskRepo)
    taskH := handler.NewTaskHandler(taskSvc)
    // ...
}
```

Test:
```go
type mockRepo struct{}
func (m *mockRepo) Insert(ctx context.Context, title string) (*repository.Task, error) {
    return &repository.Task{ID: 1, Title: title}, nil
}

func TestCreate(t *testing.T) {
    svc := service.NewTaskService(&mockRepo{})
    task, err := svc.Create(context.Background(), "test")
    // assert...
}
```""",
    dene="""1. TaskRepository arayüzünü tanımla.
2. main.go'da wiring yap.
3. mockRepo ile service unit testi yaz; `go test ./internal/service/...` çalıştır.""",
    hatalar=[
        ("Service içinde pool.New çağırmak", "Repository main'de oluşturulup enjekte edilsin"),
        ("Global değişkenle singleton", "Constructor injection tercih et"),
        ("Arayüz yerine somut tip", "Test için arayüz kullan"),
        ("Handler'a doğrudan repo vermek", "Handler → Service → Repository zinciri"),
    ],
    quiz=[
        ("Composition root nedir?", "Tüm bağımlılıkların birleştirildiği yer — genelde main.go"),
        ("DI neden test kolaylaştırır?", "Mock bağımlılık enjekte edilebilir"),
        ("Manuel DI yeterli mi?", "Küçük-orta projelerde evet; Wire/fx opsiyonel"),
    ],
    odev="""UserService için mock repository ile 3 unit test yaz: Create başarılı, boş email, duplicate email.""",
    next_link="01-08-google-wire-veya-uber-fx-opsiyonel.md",
    next_title="Ders 4.1.8 — google/wire",
)

# ── 4.1.8 ──
L(
    file="01-08-google-wire-veya-uber-fx-opsiyonel.md", num="4.1.8",
    title="google/wire veya uber/fx (opsiyonel)", level="🟡", sure="35 dk", prereq="4.1.7",
    nedir="""Büyük projelerde manuel wiring uzayabilir. **google/wire** compile-time DI; **uber/fx** runtime DI framework'üdür.

TaskFlow küçükken manuel wiring yeterli; 20+ bileşen olunca Wire otomatik `wire_gen.go` üretir.

**Not:** Bu ders opsiyonel — önce manuel DI'ı iyi öğren.""",
    neden="""main.go 200 satır wiring içeriyorsa bakım zorlaşır. Wire provider set'leri ile bağımlılık grafiği declarative tanımlanır; derleme zamanında hata yakalanır (eksik provider).""",
    nasil="""### google/wire örneği

```go
// internal/di/wire.go
//go:build wireinject

package di

import (
    "github.com/google/wire"
    "github.com/jackc/pgx/v5/pgxpool"
    "github.com/you/taskflow/internal/handler"
    "github.com/you/taskflow/internal/repository"
    "github.com/you/taskflow/internal/service"
)

func InitializeApp(pool *pgxpool.Pool) *handler.TaskHandler {
    wire.Build(
        repository.NewPostgresTaskRepo,
        wire.Bind(new(repository.TaskRepository), new(*repository.PostgresTaskRepo)),
        service.NewTaskService,
        handler.NewTaskHandler,
    )
    return nil
}
```

```bash
go install github.com/google/wire/cmd/wire@latest
wire ./internal/di
```

main.go:
```go
taskH := di.InitializeApp(pool)
```""",
    dene="""1. Manuel wiring'li TaskFlow'u çiz (kağıt/kroki).
2. Wire kur; tek handler için provider set dene.
3. Wire vs manuel: satır sayısı ve okunabilirlik karşılaştır.""",
    hatalar=[
        ("Küçük projede Wire zorunlu sanmak", "Manuel wiring çoğu zaman yeterli"),
        ("wireinject build tag unutmak", "//go:build wireinject gerekli"),
        ("Runtime DI ile compile-time DI karıştırmak", "Wire compile-time; fx runtime"),
        ("Provider döngüsü oluşturmak", "Wire döngüsel bağımlılıkta hata verir"),
    ],
    quiz=[
        ("Wire ne zaman kod üretir?", "wire komutu çalıştırıldığında, derleme öncesi"),
        ("fx'in farkı?", "Runtime lifecycle ve hook yönetimi sunar"),
        ("TaskFlow'da hangisi önerilir?", "Başlangıçta manuel; büyüyünce Wire değerlendir"),
    ],
    odev="""Wire ile TaskHandler + UserHandler wiring'i yap. wire_gen.go'yu commit et; README'ye wire komutunu ekle.""",
    next_link="01-09-makefile-make-run-make-test-make-build.md",
    next_title="Ders 4.1.9 — Makefile",
)

# ── 4.1.9 ──
L(
    file="01-09-makefile-make-run-make-test-make-build.md", num="4.1.9",
    title="Makefile — make run, make test, make build", level="🟡", sure="25 dk", prereq="4.1.8",
    nedir="""**Makefile**, tekrarlayan geliştirme komutlarını kısa alias'lara bağlar: `make run`, `make test`, `make migrate`.

TaskFlow ekibi aynı komutları kullanır; README'de uzun go/docker komutları yazmaya gerek kalmaz.""",
    neden="""Yeni geliştirici 'nasıl çalıştırırım?' sorusuna tek cevap: `make run`. CI pipeline da aynı hedefleri çağırır — dev ve CI tutarlı kalır.""",
    nasil="""```makefile
# Makefile
.PHONY: run test build migrate docker-up lint

run:
	go run ./cmd/api

test:
	go test ./... -count=1 -race

build:
	CGO_ENABLED=0 go build -o bin/taskflow ./cmd/api

migrate:
	migrate -path migrations -database "$(DATABASE_URL)" up

docker-up:
	docker compose up -d

lint:
	golangci-lint run ./...

dev: docker-up
	sleep 2
	$(MAKE) migrate
	$(MAKE) run
```""",
    dene="""1. Makefile'ı proje köküne ekle.
2. `make docker-up` → `make migrate` → `make run` zincirini dene.
3. `make test` ile tüm testleri çalıştır.""",
    hatalar=[
        ("Tab yerine space kullanmak", "Makefile'da satır başı TAB zorunlu"),
        ("Windows'ta make yok sanmak", "choco install make veya WSL kullan"),
        ("Secret'ı Makefile'a yazmak", "DATABASE_URL ortam değişkeninden gelsin"),
        (".PHONY unutmak", "Dosya adı çakışmasını önler"),
    ],
    quiz=[
        (".PHONY ne işe yarar?", "Hedefin dosya adı olmadığını belirtir"),
        ("make dev neden faydalı?", "Docker + migrate + run tek komutta"),
        ("CI'da Makefile kullanılır mı?", "Evet, tutarlılık için"),
    ],
    odev="""`make seed` hedefi ekle: test kullanıcıları ve görevler eklesin. `make help` ile tüm hedefleri listele.""",
    next_link="01-10-air-hot-reload-gelistirme.md",
    next_title="Ders 4.1.10 — air",
)

# ── 4.1.10 ──
L(
    file="01-10-air-hot-reload-gelistirme.md", num="4.1.10",
    title="air — hot reload geliştirme", level="🟡", sure="25 dk", prereq="4.1.9",
    nedir="""**air**, Go dosyalarında değişiklik algılandığında uygulamayı otomatik yeniden derleyip başlatır.

**Benzetme:** Canlı yayın provası — her düzeltmede 'yeniden başlat' tuşuna basmana gerek kalmaz.

TaskFlow geliştirirken `air` ile `go run` yerine hot reload kullanırsın.""",
    neden="""Her kod değişikliğinde Ctrl+C + go run 30 sanat kaybettirir. air ile döngü: kaydet → otomatik rebuild → test et. Geliştirme hızı artar.""",
    nasil="""```toml
# .air.toml
root = "."
tmp_dir = "tmp"

[build]
  cmd = "go build -o ./tmp/taskflow ./cmd/api"
  bin = "./tmp/taskflow"
  include_ext = ["go", "tpl", "tmpl", "html"]
  exclude_dir = ["tmp", "vendor", "migrations"]
  delay = 1000

[log]
  time = true
```

```bash
go install github.com/air-verse/air@latest
air
```

`.gitignore`:
```
tmp/
```""",
    dene="""1. `.air.toml` oluştur; `air` ile TaskFlow'u başlat.
2. Handler'da JSON alanı ekle; kaydet — otomatik restart logunu gör.
3. Syntax hatası yap; air'in hata mesajını gözlemle.""",
    hatalar=[
        ("tmp/ klasörünü commit etmek", ".gitignore'a ekle"),
        ("Production'da air kullanmak", "Sadece geliştirme aracı"),
        ("migrate SQL'ini include etmek", "exclude_dir ile migrations hariç tut"),
        ("air olmadan ekip standardı belirsiz", "README'de dev komutu: air veya make dev"),
    ],
    quiz=[
        ("air ne zaman tetiklenir?", "İzlenen dosyalarda değişiklik algılandığında"),
        ("tmp_dir neden gerekli?", "Derlenmiş binary geçici dizinde tutulur"),
        ("air vs go run farkı?", "air otomatik yeniden başlatır; go run manuel"),
    ],
    odev="""Makefile'a `make dev-air` ekle: docker-up sonrası air çalışsın. Ekip README'sine geliştirme akışını yaz.""",
    next_link="02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md",
    next_title="Ders 4.2.1 — REST prensipleri",
)

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.2 — REST API
# ═══════════════════════════════════════════════════════════════════

L(
    file="02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md", num="4.2.1",
    title="REST prensipleri — kaynak, temsil, durumsuzluk", level="🟡", sure="30 dk", prereq="4.1.10",
    nedir="""**REST**, HTTP üzerinden kaynaklara (resource) erişim stilidir.

- **Kaynak:** tasks, users, projects (TaskFlow varlıkları)
- **Temsil:** JSON gövdesi
- **Durumsuzluk:** Sunucu istemci oturumu tutmaz; her istek JWT veya API key taşır

```
GET    /v1/tasks/42   → tasks kaynağının 42 numaralı temsili
POST   /v1/tasks      → yeni task oluştur
PUT    /v1/tasks/42   → tam güncelleme
PATCH  /v1/tasks/42   → kısmi güncelleme
DELETE /v1/tasks/42   → sil
```""",
    neden="""Tutarsız endpoint isimlendirmesi (`/getTask`, `/createTask`) API tüketicisini zorlar. REST kaynak odaklı URL'ler ve HTTP fiilleri ile öngörülebilir API üretir.""",
    nasil="""TaskFlow REST route'ları:

```go
v1 := app.Group("/v1")
tasks := v1.Group("/tasks")
tasks.Get("/", taskH.List)
tasks.Post("/", taskH.Create)
tasks.Get("/:id", taskH.GetByID)
tasks.Put("/:id", taskH.Update)
tasks.Delete("/:id", taskH.Delete)

users := v1.Group("/users")
users.Get("/", userH.List)
users.Post("/", userH.Register)
```

İsimlendirme kuralları:
- Çoğul isim: `/tasks` ✓, `/task` ✗
- Fiil URL'de yok: `/tasks/42/complete` yerine `PATCH /tasks/42` + `{"status":"done"}`""",
    dene="""1. TaskFlow için REST endpoint tablosu çiz (method, path, açıklama).
2. Postman veya curl ile GET/POST dene.
3. Yanlış fiil kullanımını (`GET /v1/createTask`) neden kaçınacağını not al.""",
    hatalar=[
        ("URL'de fiil kullanmak", "HTTP method fiili taşır; path kaynak olmalı"),
        ("Tekil kaynak adı", "Çoğul kullan: /tasks"),
        ("Durum bilgisini sadece sunucuda tutmak", "JWT/API key ile istemci kimliği taşı"),
        ("Her işlem için POST", "GET okuma, DELETE silme için uygun method seç"),
    ],
    quiz=[
        ("REST'te kaynak nedir?", "URL ile tanımlanan domain varlığı (task, user)"),
        ("Durumsuzluk ne demek?", "Sunucu istemci oturumu saklamaz"),
        ("POST /v1/tasks ne yapar?", "Yeni task kaynağı oluşturur"),
    ],
    odev="""TaskFlow `projects` kaynağı için REST tablosu ve 5 route tanımla; henüz handler yazmadan API sözleşmesi dokümanı oluştur.""",
    next_link="02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md",
    next_title="Ders 4.2.2 — HTTP durum kodları",
)

L(
    file="02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md", num="4.2.2",
    title="HTTP durum kodları — ne zaman 200, 201, 400, 401, 403, 404, 409, 422, 500?", level="🟡", sure="30 dk", prereq="4.2.1",
    nedir="""HTTP durum kodları istemciye **sonucun sınıfını** söyler.

| Kod | Ne zaman | TaskFlow örneği |
|-----|----------|-----------------|
| 200 | Başarılı okuma/güncelleme | GET /tasks/1 |
| 201 | Kaynak oluşturuldu | POST /tasks |
| 400 | Geçersiz istek formatı | Bozuk JSON |
| 401 | Kimlik yok/geçersiz | JWT eksik |
| 403 | Yetki yok | User admin paneline erişemez |
| 404 | Kaynak yok | tasks/9999 |
| 409 | Çakışma | Aynı email ile kayıt |
| 422 | Doğrulama hatası | Boş title |
| 500 | Sunucu hatası | DB bağlantı koptu |""",
    neden="""Her hataya 200 + `{error: true}` dönersen istemci retry/redirect kararını veremez. Doğru status kodu monitoring ve API client'ları için kritiktir.""",
    nasil="""```go
func (h *TaskHandler) Create(c fiber.Ctx) error {
    var req CreateTaskRequest
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    task, err := h.svc.Create(c.Context(), req)
    if err != nil {
        var ve *service.ValidationError
        if errors.As(err, &ve) {
            return fiber.NewError(fiber.StatusUnprocessableEntity, ve.Message)
        }
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(task)
}

func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    id, _ := c.ParamsInt("id")
    task, err := h.svc.GetByID(c.Context(), int64(id))
    if errors.Is(err, repository.ErrNotFound) {
        return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")
    }
    if err != nil {
        return err
    }
    return c.JSON(task)
}
```""",
    dene="""1. Var olmayan task: `curl -i localhost:3000/v1/tasks/99999` → 404
2. Bozuk JSON POST → 400
3. Boş title POST → 422
4. Authorization header olmadan korumalı route → 401""",
    hatalar=[
        ("Her şeye 200 dönmek", "Hata durumunda uygun 4xx/5xx kullan"),
        ("404 yerine 403 (kaynak gizleme)", "Varlık gizleniyorsa 404 tercih et"),
        ("500'ü validation için kullanmak", "422 iş kuralı/doğrulama içindir"),
        ("201'de Location header unutmak", "İsteğe bağlı: Location: /v1/tasks/42"),
    ],
    quiz=[
        ("201 ne zaman?", "Yeni kaynak başarıyla oluşturulduğunda"),
        ("401 vs 403 farkı?", "401 kimlik yok; 403 kimlik var ama yetki yok"),
        ("409 örneği?", "Duplicate email kaydı"),
    ],
    odev="""TaskFlow endpoint'leri için status kod matrisi tablosu oluştur; ErrorHandler bu tabloya uygun map yapsın.""",
    next_link="02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md",
    next_title="Ders 4.2.3 — Yanıt formatı",
)

L(
    file="02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md", num="4.2.3",
    title="Tutarlı yanıt formatı (envelope): { success, data, error, meta }", level="🟡", sure="25 dk", prereq="4.2.2",
    nedir="""**Envelope (zarf)** pattern, tüm API yanıtlarını aynı JSON yapısına sarar:

```json
{
  "success": true,
  "data": { "id": 1, "title": "Fiber öğren" },
  "error": null,
  "meta": { "page": 1, "total": 100 }
}
```

Hata durumunda:
```json
{
  "success": false,
  "data": null,
  "error": { "code": "VALIDATION", "message": "başlık boş" }
}
```""",
    neden="""Bazı endpoint ham dizi, bazısı `{items:[]}` dönerse frontend karmaşıklaşır. Tek format parsing, hata gösterimi ve loglama kolaylaştırır.""",
    nasil="""```go
// pkg/response/envelope.go
type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
    Error   *ErrorBody  `json:"error,omitempty"`
    Meta    interface{} `json:"meta,omitempty"`
}

// internal/handler/task_handler.go
func (h *TaskHandler) List(c fiber.Ctx) error {
    page := c.QueryInt("page", 1)
    limit := c.QueryInt("limit", 20)
    tasks, total, err := h.svc.List(c.Context(), page, limit)
    if err != nil {
        return err
    }
    return c.JSON(response.Envelope{
        Success: true,
        Data:    tasks,
        Meta:    pagination.NewMeta(page, limit, total),
    })
}
```""",
    dene="""1. Tüm TaskFlow handler'larını Envelope formatına geçir.
2. Başarılı ve hatalı yanıtları curl ile karşılaştır.
3. Frontend veya jq ile ` .success` alanını filtrele.""",
    hatalar=[
        ("Bazı endpoint'lerde ham JSON", "Tüm public API envelope kullanmalı"),
        ("error alanında stack trace", "Production'da iç detay sızdırma"),
        ("meta'yı her yanıtta zorunlu kılmak", "Sadece listelerde sayfalama meta"),
        ("success:false ama HTTP 200", "HTTP status ile envelope tutarlı olsun"),
    ],
    quiz=[
        ("Envelope'un faydası?", "Tutarlı parsing ve hata işleme"),
        ("meta ne zaman kullanılır?", "Sayfalama, rate limit gibi ek bilgi"),
        ("error.code neden gerekli?", "İstemci programatik hata ayrımı yapar"),
    ],
    odev="""ErrorHandler envelope formatında hata dönsün; `VALIDATION`, `NOT_FOUND`, `INTERNAL` kodları tanımla.""",
    next_link="02-04-api-versiyonlama-v1-v2-veya-header.md",
    next_title="Ders 4.2.4 — API versiyonlama",
)

L(
    file="02-04-api-versiyonlama-v1-v2-veya-header.md", num="4.2.4",
    title="API versiyonlama: /v1/, /v2/ veya header", level="🟡", sure="25 dk", prereq="4.2.3",
    nedir="""API değiştiğinde eski istemciler kırılmamalı. **Versiyonlama** bunu sağlar.

Yaygın yöntemler:
1. **URL prefix:** `/v1/tasks`, `/v2/tasks` (TaskFlow tercihi)
2. **Header:** `Accept: application/vnd.taskflow.v2+json`
3. **Query:** `?version=2` (daha az tercih edilir)""",
    neden="""Task response'a zorunlu alan eklediğinde v1 istemcileri etkilenmemeli. v2'de yeni şema, v1 deprecated ama çalışır kalmalı.""",
    nasil="""```go
// internal/router/router.go
func Setup(app *fiber.App, deps *Deps) {
    v1 := app.Group("/v1")
    registerV1(v1, deps)

    v2 := app.Group("/v2")
    registerV2(v2, deps)
}

func registerV1(r fiber.Router, deps *Deps) {
    r.Get("/tasks/:id", deps.TaskV1.GetByID)
}

func registerV2(r fiber.Router, deps *Deps) {
    r.Get("/tasks/:id", deps.TaskV2.GetByID) // assignee alanı eklendi
}
```

Deprecation header:
```go
c.Set("Deprecation", "true")
c.Set("Sunset", "2026-12-31")
c.Set("Link", "</v2/tasks>; rel=\"successor-version\"")
```""",
    dene="""1. v1 ve v2 task handler'ları farklı JSON dönsün.
2. curl ile her iki versiyonu test et.
3. v1 yanıtına Deprecation header ekle.""",
    hatalar=[
        ("Breaking change'i v1'e eklemek", "Yeni davranış v2'de"),
        ("Versiyonsuz public API", "En baştan /v1/ kullan"),
        ("Çok fazla aktif versiyon", "2-3 versiyon yeter; eskiyi sunset et"),
        ("Versiyonu sadece dokümante etmek", "URL veya header ile zorunlu kıl"),
    ],
    quiz=[
        ("URL versiyonlama avantajı?", "Basit, cache ve routing kolay"),
        ("Sunset header ne?", "Versiyonun kaldırılacağı tarih"),
        ("TaskFlow neden /v1/ kullanır?", "Açık, test edilebilir, standart"),
    ],
    odev="""v2 task listesine `assignee_name` alanı ekle; v1 aynı kalsın. CHANGELOG.md'ye breaking/non-breaking ayrımı yaz.""",
    next_link="02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md",
    next_title="Ders 4.2.5 — Sayfalama",
)

L(
    file="02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md", num="4.2.5",
    title="Sayfalama: ?page=1&limit=20, cursor-based pagination", level="🟡", sure="30 dk", prereq="4.2.4",
    nedir="""Büyük listeleri tek seferde döndürmek performansı öldürür. **Sayfalama** veriyi parçalara böler.

**Offset (page/limit):** `?page=2&limit=20` → 21-40 arası kayıtlar
**Cursor:** `?cursor=eyJpZCI6MTAwfQ&limit=20` → son görülen ID'den sonrası

TaskFlow varsayılan: page=1, limit=20, max limit=100.""",
    neden="""10.000 task'ı tek JSON'da döndürmek hem DB hem network hem bellek yükü yaratır. Mobil istemci sayfa sayfa yükler.""",
    nasil="""Offset pagination:

```go
func (r *PostgresTaskRepo) List(ctx context.Context, page, limit int) ([]Task, int64, error) {
    offset := (page - 1) * limit
    var total int64
    _ = r.pool.QueryRow(ctx, `SELECT COUNT(*) FROM tasks WHERE deleted_at IS NULL`).Scan(&total)

    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE deleted_at IS NULL
         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)
    // ...
    return tasks, total, err
}
```

Cursor pagination (büyük tablolar):
```go
func (r *PostgresTaskRepo) ListAfter(ctx context.Context, cursor int64, limit int) ([]Task, error) {
    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE id > $1 AND deleted_at IS NULL
         ORDER BY id LIMIT $2`, cursor, limit)
    // ...
}
```""",
    dene="""1. GET /v1/tasks?page=1&limit=5 test et.
2. meta.total_pages değerini doğrula.
3. limit=1000 gönder; max limit ile kırpıldığını gör.""",
    hatalar=[
        ("Limit üst sınırı olmaması", "Max 100 gibi cap koy"),
        ("page=0 veya negatif", "Normalize et: min 1"),
        ("COUNT(*) her istekte pahalı", "Büyük tabloda cursor veya tahmini total"),
        ("Offset derin sayfalarda yavaş", "Milyon satırda cursor tercih et"),
    ],
    quiz=[
        ("Offset vs cursor?", "Offset basit; cursor büyük veride stabil performans"),
        ("meta.total ne işe yarar?", "Toplam kayıt sayısı; UI sayfa sayısı hesaplar"),
        ("Default limit neden 20?", "UX ve performans dengesi"),
    ],
    odev="""Task listesine cursor-based alternatif endpoint ekle: GET /v1/tasks/cursor?after_id=100&limit=20""",
    next_link="02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md",
    next_title="Ders 4.2.6 — Filtreleme",
)

L(
    file="02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md", num="4.2.6",
    title="Filtreleme ve sıralama: ?sort=created_at&order=desc", level="🟡", sure="25 dk", prereq="4.2.5",
    nedir="""İstemci listeyi **filtreleyip sıralayabilir:**

```
GET /v1/tasks?status=open&assignee=5&sort=created_at&order=desc
GET /v1/tasks?q=fiber&sort=due_date&order=asc
```

Query parametreleri filtre (WHERE) ve sıralama (ORDER BY) belirler.""",
    neden="""Tüm task'ları client'ta filtrelemek verimsiz. DB indeksli kolonlarda filtre yapmak hızlıdır.""",
    nasil="""```go
type TaskFilter struct {
    Status   string
    Assignee *int64
    Query    string
    Sort     string
    Order    string
}

func (r *PostgresTaskRepo) ListFiltered(ctx context.Context, f TaskFilter, page, limit int) ([]Task, int64, error) {
    allowedSort := map[string]string{
        "created_at": "created_at",
        "due_date":   "due_date",
        "title":      "title",
    }
    sortCol := allowedSort[f.Sort]
    if sortCol == "" {
        sortCol = "created_at"
    }
    order := "DESC"
    if strings.EqualFold(f.Order, "asc") {
        order = "ASC"
    }

    qb := sq.Select("id", "title", "status").From("tasks").Where("deleted_at IS NULL")
    if f.Status != "" {
        qb = qb.Where(sq.Eq{"status": f.Status})
    }
    if f.Query != "" {
        qb = qb.Where("title ILIKE ?", "%"+f.Query+"%")
    }
    qb = qb.OrderBy(sortCol + " " + order).Limit(uint64(limit)).Offset(uint64((page-1)*limit))
    // squirrel veya manuel parametreli SQL
}
```

**Whitelist zorunlu:** Kullanıcı girdisini doğrudan ORDER BY'a koyma (SQL injection).""",
    dene="""1. status=open filtresi ile listele.
2. sort=due_date&order=asc dene.
3. sort=;DROP TABLE-- gönder; whitelist'in koruduğunu doğrula.""",
    hatalar=[
        ("ORDER BY'da ham kullanıcı girdisi", "Whitelist ile sütun seç"),
        ("ILIKE'de index yok", "Sık aranan kolonlara index"),
        ("Çok fazla filtre kombinasyonu", "Dokümante et; desteklenmeyeni yok say"),
        ("Default sort belirsiz", "created_at DESC varsayılan"),
    ],
    quiz=[
        ("Whitelist neden gerekli?", "SQL injection önleme"),
        ("ILIKE ne yapar?", "Case-insensitive pattern eşleme (PostgreSQL)"),
        ("q parametresi tipik kullanım?", "Başlıkta metin arama"),
    ],
    odev="""TaskFilter'a due_before/due_after tarih filtresi ekle; OpenAPI query param dokümantasyonu yaz.""",
    next_link="02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md",
    next_title="Ders 4.2.7 — CRUD endpoint'leri",
)

L(
    file="02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md", num="4.2.7",
    title="CRUD endpoint'leri — kullanıcı yönetimi örneği", level="🟡", sure="40 dk", prereq="4.2.6",
    nedir="""**CRUD** — Create, Read, Update, Delete. TaskFlow kullanıcı yönetimi tam REST CRUD örneğidir.

| Method | Path | İşlem |
|--------|------|-------|
| POST | /v1/users | Kayıt |
| GET | /v1/users | Liste |
| GET | /v1/users/:id | Detay |
| PUT | /v1/users/:id | Tam güncelleme |
| PATCH | /v1/users/:id | Kısmi güncelleme |
| DELETE | /v1/users/:id | Sil |""",
    neden="""Kullanıcı yönetimi auth modülünün temelidir. CRUD'u doğru kurmak JWT, RBAC derslerinin ön koşuludur.""",
    nasil="""```go
// internal/handler/user_handler.go
type UserHandler struct { svc *service.UserService }

func (h *UserHandler) Create(c fiber.Ctx) error {
    var req service.CreateUserInput
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Create(c.Context(), req)
    if err != nil {
        return mapUserError(err)
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(user))
}

func (h *UserHandler) Update(c fiber.Ctx) error {
    id, _ := c.ParamsInt("id")
    var req service.UpdateUserInput
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Update(c.Context(), int64(id), req)
    if err != nil {
        return mapUserError(err)
    }
    return c.JSON(response.OK(user))
}
```

Repository:
```go
func (r *PostgresUserRepo) Insert(ctx context.Context, u *User) error {
    return r.pool.QueryRow(ctx,
        `INSERT INTO users (email, name, password_hash) VALUES ($1,$2,$3) RETURNING id`,
        u.Email, u.Name, u.PasswordHash).Scan(&u.ID)
}
```""",
    dene="""1. POST /v1/users ile kullanıcı oluştur.
2. GET /v1/users/:id ile oku.
3. PATCH ile name güncelle.
4. DELETE ile sil; tekrar GET → 404.""",
    hatalar=[
        ("password_hash'i JSON'da dönmek", "Password alanını json:\"-\" ile gizle"),
        ("PUT'ta tüm alan zorunlu", "PATCH ile kısmi güncelleme sun"),
        ("Silinen kullanıcıyı hard delete", "Soft delete düşün (4.3.11)"),
        ("Email unique kontrolü yok", "409 Conflict döndür"),
    ],
    quiz=[
        ("PUT vs PATCH?", "PUT tam kaynak; PATCH kısmi alan güncelleme"),
        ("Create hangi status?", "201 Created"),
        ("Password response'da olmalı mı?", "Hayır, asla"),
    ],
    odev="""User CRUD'un tamamını yaz; integration test ile POST→GET→PATCH→DELETE akışını doğrula.""",
    next_link="02-08-errorhandler-merkezi-hata-yonetimi.md",
    next_title="Ders 4.2.8 — ErrorHandler",
)

L(
    file="02-08-errorhandler-merkezi-hata-yonetimi.md", num="4.2.8",
    title="ErrorHandler — merkezi hata yönetimi", level="🟡", sure="30 dk", prereq="4.2.7",
    nedir="""Fiber **ErrorHandler**, handler'lardan dönen hataları tek noktada yakalar ve tutarlı JSON üretir.

Handler'da `return err` yeterli; status code ve mesaj ErrorHandler tarafından belirlenir.""",
    neden="""Her handler'da `c.Status(500).JSON(...)` tekrarı bakım kabusudur. Merkezi handler loglama, envelope formatı ve production'da stack trace gizleme sağlar.""",
    nasil="""```go
// internal/middleware/error_handler.go
func ErrorHandler(c fiber.Ctx, err error) error {
    code := fiber.StatusInternalServerError
    msg := "sunucu hatası"
    errCode := "INTERNAL"

    var fe *fiber.Error
    if errors.As(err, &fe) {
        code = fe.Code
        msg = fe.Message
        errCode = mapStatusToCode(fe.Code)
    }

    log.Printf("request_id=%v err=%v", c.Locals("request_id"), err)

    return c.Status(code).JSON(response.Envelope{
        Success: false,
        Error:   &response.ErrorBody{Code: errCode, Message: msg},
    })
}

// cmd/api/main.go
app := fiber.New(fiber.Config{ErrorHandler: middleware.ErrorHandler})
```""",
    dene="""1. ErrorHandler'ı bağla.
2. Bilerek 404 ve 500 tetikle; envelope formatını doğrula.
3. Production modunda internal error mesajının generic olduğunu kontrol et.""",
    hatalar=[
        ("Handler'da her hatayı manuel JSON'lamak", "return fiber.NewError veya return err"),
        ("Stack trace client'a göndermek", "Sadece logla"),
        ("ErrorHandler'da panic yutmak", "panic recovery ayrı middleware"),
        ("Log'da request_id olmaması", "RequestID middleware ile eşle"),
    ],
    quiz=[
        ("ErrorHandler ne zaman çalışır?", "Handler error döndürdüğünde"),
        ("fiber.Error avantajı?", "HTTP status + mesaj taşır"),
        ("Production'da 500 mesajı?", "Generic; detay logda"),
    ],
    odev="""ErrorHandler'a `ValidationError`, `NotFoundError` custom tip desteği ekle; errCode otomatik eşlensin.""",
    next_link="02-09-fiber-newerror-fiber-newerrorf.md",
    next_title="Ders 4.2.9 — fiber.NewError",
)

L(
    file="02-09-fiber-newerror-fiber-newerrorf.md", num="4.2.9",
    title="fiber.NewError, fiber.NewErrorf", level="🟡", sure="20 dk", prereq="4.2.8",
    nedir="""`fiber.NewError(code, message)` ve `fiber.NewErrorf(code, format, args...)` HTTP status taşıyan hata oluşturur.

ErrorHandler `*fiber.Error` tipini tanır ve doğru status ile yanıt verir.""",
    neden="""`errors.New("not found")` status bilgisi taşımaz; ErrorHandler 500 döner. fiber.NewError ile 404/403/422 açıkça belirtilir.""",
    nasil="""```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    id, err := c.ParamsInt("id")
    if err != nil || id <= 0 {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz id")
    }
    task, err := h.svc.GetByID(c.Context(), int64(id))
    if errors.Is(err, repository.ErrNotFound) {
        return fiber.NewErrorf(fiber.StatusNotFound, "görev %d bulunamadı", id)
    }
    if err != nil {
        return err // 500
    }
    return c.JSON(response.OK(task))
}
```""",
    dene="""1. Geçersiz id ile GET → 400
2. Olmayan id → 404, mesajda id görünsün
3. ErrorHandler log çıktısını incele""",
    hatalar=[
        ("fmt.Errorf ile 404 dönmeye çalışmak", "fiber.NewError kullan"),
        ("Sensitive bilgiyi error mesajına yazmak", "Generic mesaj; detay logda"),
        ("Her yerde magic number", "const veya helper: ErrNotFound()"),
        ("Error'u swallow etmek", "return etmeyi unutma"),
    ],
    quiz=[
        ("NewError vs errors.New?", "NewError HTTP code taşır"),
        ("NewErrorf ne zaman?", "Formatlı mesaj gerektiğinde"),
        ("ErrorHandler fiber.Error'ı nasıl ayırır?", "errors.As ile"),
    ],
    odev="""internal/apperr paketi oluştur: NotFound(msg), BadRequest(msg) helper'ları fiber.NewError dönsün.""",
    next_link="02-10-validation-hatalari-422-unprocessable-entity.md",
    next_title="Ders 4.2.10 — Validation 422",
)

L(
    file="02-10-validation-hatalari-422-unprocessable-entity.md", num="4.2.10",
    title="Validation hataları → 422 Unprocessable Entity", level="🟡", sure="25 dk", prereq="4.2.9",
    nedir="""**422 Unprocessable Entity**, istek JSON olarak geçerli ama **iş kuralları/doğrulama** başarısız olduğunda kullanılır.

400 = bozuk JSON/syntax; 422 = anlaşıldı ama reddedildi (boş title, geçersiz email).""",
    neden="""400 ile validation karışırsa istemci JSON parser mı field mı hatalı ayırt edemez. 422 ile form alanı hataları gösterilebilir.""",
    nasil="""```go
type CreateTaskRequest struct {
    Title    string `json:"title" validate:"required,min=1,max=200"`
    DueDate  string `json:"due_date" validate:"omitempty,datetime=2006-01-02"`
}

func (h *TaskHandler) Create(c fiber.Ctx) error {
    var req CreateTaskRequest
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    if errs := validate.Struct(req); len(errs) > 0 {
        return c.Status(fiber.StatusUnprocessableEntity).JSON(response.Envelope{
            Success: false,
            Error:   &response.ErrorBody{Code: "VALIDATION", Message: "doğrulama hatası"},
            Data:    errs, // field → message map
        })
    }
    // ...
}
```

go-playground/validator ile struct tag doğrulama yaygındır.""",
    dene="""1. Boş title POST → 422 + field hataları
2. Bozuk JSON → 400
3. 200 karakterden uzun title → 422""",
    hatalar=[
        ("Validation için 400 kullanmak", "422 tercih et"),
        ("Tek generic mesaj", "Alan bazlı hata listesi dön"),
        ("Service'te Fiber status", "Service ValidationError dönsün; handler map etsin"),
        ("Client-side validation'a güvenmek", "Sunucu tarafı zorunlu"),
    ],
    quiz=[
        ("400 vs 422?", "400 format; 422 semantik/doğrulama"),
        ("validate tag ne yapar?", "Struct alanı kurallarını tanımlar"),
        ("Data alanında ne döner?", "Field hata listesi"),
    ],
    odev="""User register için email format, password min 8 karakter validation; 422 yanıtında fields array döndür.""",
    next_link="02-11-redirect-api-ve-flash-mesajlar.md",
    next_title="Ders 4.2.11 — Redirect API",
)

L(
    file="02-11-redirect-api-ve-flash-mesajlar.md", num="4.2.11",
    title="Redirect API ve flash mesajlar", level="🟡", sure="20 dk", prereq="4.2.10",
    nedir="""Saf REST API'ler genelde JSON döner; **redirect** (302/303) ve **flash mesaj** daha çok server-rendered web içindir.

Yine de TaskFlow'da OAuth callback, eski URL yönlendirme veya hybrid (API + admin panel) senaryolarda gerekebilir.""",
    neden="""POST sonrası tarayıcıyı başka sayfaya yönlendirmek için 303 See Other kullanılır. Flash mesaj bir sonraki istekte gösterilecek geçici bildirimdir (session/cookie).""",
    nasil="""```go
// OAuth callback örneği
app.Get("/auth/callback", func(c fiber.Ctx) error {
    code := c.Query("code")
    token, err := exchangeCode(code)
    if err != nil {
        return c.Redirect().To("/login?error=oauth_failed")
    }
    c.Cookie(&fiber.Cookie{
        Name:     "tf_session",
        Value:    token,
        HTTPOnly: true,
        Secure:   true,
        SameSite: "Lax",
    })
    return c.Redirect().Status(fiber.StatusSeeOther).To("/dashboard")
})

// Flash (session store ile — 4.4.5)
session.Set("flash", "Görev oluşturuldu")
return c.Redirect().To("/tasks")
```""",
    dene="""1. Basit redirect route yaz; curl -I ile Location header kontrol et.
2. 303 vs 302 farkını dokümante et.
3. API-only client için redirect yerine JSON tercih et.""",
    hatalar=[
        ("API client'a HTML redirect", "JSON API'de 201 + body yeterli"),
        ("Flash'ı kalıcı cookie yapmak", "Tek kullanımlık; okuyunca sil"),
        ("Open redirect açığı", "To() URL whitelist"),
        ("POST redirect'te 302", "303 See Other tercih et"),
    ],
    quiz=[
        ("303 ne zaman?", "POST sonrası GET'e yönlendirme"),
        ("Flash mesaj nerede saklanır?", "Session veya imzalı cookie"),
        ("TaskFlow REST API redirect kullanır mı?", "Genelde hayır; OAuth hariç"),
    ],
    odev="""OAuth callback mock route yaz; başarılı/başarısız redirect senaryolarını test et.""",
    next_link="02-12-content-negotiation-ve-accept-header.md",
    next_title="Ders 4.2.12 — Content negotiation",
)

L(
    file="02-12-content-negotiation-ve-accept-header.md", num="4.2.12",
    title="Content negotiation ve Accept header", level="🟡", sure="20 dk", prereq="4.2.11",
    nedir="""**Content negotiation**, istemcinin tercih ettiği yanıt formatını `Accept` header ile belirtmesidir.

```
Accept: application/json
Accept: application/xml
Accept: application/vnd.taskflow.v1+json
```

TaskFlow varsayılan: JSON; XML desteği opsiyonel.""",
    neden="""Aynı endpoint farklı format dönebilir (JSON/XML). Accept ile istemci kontrol eder. API versiyonlama header tabanlı yapılıyorsa Accept kullanılır.""",
    nasil="""```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    task, err := h.svc.GetByID(c.Context(), id)
    if err != nil {
        return err
    }
    accept := c.Get("Accept")
    if strings.Contains(accept, "application/xml") {
        c.Set("Content-Type", "application/xml")
        return xml.NewEncoder(c).Encode(task)
    }
    return c.JSON(task)
}

// Veya middleware
app.Use(func(c fiber.Ctx) error {
    if c.Get("Accept") == "" {
        c.Set("Accept", "application/json")
    }
    return c.Next()
})
```""",
    dene="""1. Accept: application/json ile GET
2. Desteklenmeyen Accept → 406 Not Acceptable dene
3. Content-Type request header ile JSON POST""",
    hatalar=[
        ("Accept kontrolü olmadan XML varsaymak", "Default JSON"),
        ("406 dönmeyi unutmak", "Desteklenmeyen format reddedilsin"),
        ("Charset belirtmemek", "application/json; charset=utf-8"),
        ("Her endpoint'te negotiation", "Merkezi middleware veya helper"),
    ],
    quiz=[
        ("Accept header ne belirtir?", "İstemcinin tercih ettiği yanıt formatı"),
        ("406 ne zaman?", "İstenen format sunulamıyorsa"),
        ("TaskFlow neden sadece JSON?", "Basitlik; mobil/SPA yeterli"),
    ],
    odev="""Accept middleware yaz: sadece application/json kabul et; diğerlerine 406 döndür.""",
    next_link="02-13-hateoas-temelleri-opsiyonel.md",
    next_title="Ders 4.2.13 — HATEOAS",
)

L(
    file="02-13-hateoas-temelleri-opsiyonel.md", num="4.2.13",
    title="HATEOAS temelleri (opsiyonel)", level="🟡", sure="25 dk", prereq="4.2.12",
    nedir="""**HATEOAS** (Hypermedia as the Engine of Application State), yanıtta ilgili aksiyonların **link** olarak verilmesidir.

```json
{
  "id": 42,
  "title": "Fiber öğren",
  "_links": {
    "self": {"href": "/v1/tasks/42"},
    "assignee": {"href": "/v1/users/3"},
    "complete": {"href": "/v1/tasks/42/complete", "method": "POST"}
  }
}
```""",
    neden="""İstemci URL'leri hardcode etmez; API evrim geçirince linkler güncellenir. Tam REST ideali hypermedia içerir; pratikte birçok API sadece JSON döner.""",
    nasil="""```go
type TaskResponse struct {
    ID     int64       `json:"id"`
    Title  string      `json:"title"`
    Links  TaskLinks   `json:"_links"`
}

type TaskLinks struct {
    Self     Link `json:"self"`
    Assignee Link `json:"assignee,omitempty"`
}

type Link struct {
    Href   string `json:"href"`
    Method string `json:"method,omitempty"`
}

func toTaskResponse(t *repository.Task, baseURL string) TaskResponse {
    return TaskResponse{
        ID: t.ID, Title: t.Title,
        Links: TaskLinks{
            Self: Link{Href: fmt.Sprintf("%s/v1/tasks/%d", baseURL, t.ID)},
        },
    }
}
```""",
    dene="""1. Task GET yanıtına _links ekle.
2. Link href'lerin doğru olduğunu curl ile kontrol et.
3. HATEOAS olmadan vs ile client kod farkını yaz.""",
    hatalar=[
        ("Her yanıtta aşırı link", "Sadece anlamlı ilişkiler"),
        ("Relative vs absolute URL karışıklığı", "Base URL config'ten"),
        ("Link method belirtmemek", "Non-GET aksiyonlarda method ekle"),
        ("HATEOAS'ı zorunlu sanmak", "Opsiyonel; ekip kararı"),
    ],
    quiz=[
        ("HATEOAS amacı?", "İstemciye navigasyon linkleri sağlamak"),
        ("_links self ne?", "Kaynağın kendi URL'i"),
        ("Neden opsiyonel?", "Basit JSON API'ler çoğu zaman yeterli"),
    ],
    odev="""Task listesinde her öğeye self link ekle; README'de HATEOAS kullanıp kullanmadığını ve nedenini açıkla.""",
    next_link="02-14-api-dokumantasyonu-swagger-openapi.md",
    next_title="Ders 4.2.14 — Swagger",
)

L(
    file="02-14-api-dokumantasyonu-swagger-openapi.md", num="4.2.14",
    title="API dokümantasyonu — Swagger/OpenAPI", level="🟡", sure="35 dk", prereq="4.2.13",
    nedir="""**OpenAPI (Swagger)**, REST API'nin makine ve insan okunabilir spesifikasyonudur.

TaskFlow endpoint'leri, request/response şemaları ve auth gereksinimleri tek YAML/JSON dosyasında tanımlanır; Swagger UI ile tarayıcıda test edilir.""",
    neden="""Dokümantasyon kod ile senkron kalmazsa güvenilmez olur. swaggo/swag ile Go comment'lerinden spec üretmek popülerdir.""",
    nasil="""```go
// @title TaskFlow API
// @version 1.0
// @host localhost:3000
// @BasePath /v1

// CreateTask godoc
// @Summary      Görev oluştur
// @Tags         tasks
// @Accept       json
// @Produce      json
// @Param        body  body  CreateTaskRequest  true  "Görev"
// @Success      201   {object}  response.Envelope
// @Failure      422   {object}  response.Envelope
// @Router       /tasks [post]
func (h *TaskHandler) Create(c fiber.Ctx) error { /* ... */ }
```

```bash
go install github.com/swaggo/swag/cmd/swag@latest
swag init -g cmd/api/main.go -o docs
```

Fiber'da swagger UI:
```go
import swagger "github.com/gofiber/swagger/v2"
app.Get("/swagger/*", swagger.HandlerDefault)
app.Static("/swagger", "./docs")
```""",
    dene="""1. swag init çalıştır.
2. /swagger/index.html aç.
3. POST /tasks'ı UI'dan dene.""",
    hatalar=[
        ("Swagger'ı manuel güncellemek", "Comment veya codegen ile otomatik"),
        ("Auth header dokümante etmemek", "@Security Bearer"),
        ("Production'da swagger açık", "Dev/staging'de aç; prod'da kapat"),
        ("Örnek response eksik", "@Success ile şema belirt"),
    ],
    quiz=[
        ("OpenAPI ne sağlar?", "Standart API spesifikasyonu"),
        ("swag init ne üretir?", "docs/swagger.json ve docs.go"),
        ("Swagger UI faydası?", "Tarayıcıdan canlı test"),
    ],
    odev="""TaskFlow'un tüm v1 endpoint'lerini swag ile dokümante et; CI'da swag init drift kontrolü ekle.""",
    next_link="03-01-sql-temelleri-select-insert-update-delete-join.md",
    next_title="Ders 4.3.1 — SQL temelleri",
)

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.3 — SQL / PostgreSQL
# ═══════════════════════════════════════════════════════════════════

L(
    file="03-01-sql-temelleri-select-insert-update-delete-join.md", num="4.3.1",
    title="SQL temelleri — SELECT, INSERT, UPDATE, DELETE, JOIN", level="🟡", sure="35 dk", prereq="4.2.14",
    nedir="""**SQL**, ilişkisel veritabanına sorgu dilidir. TaskFlow'da temel operasyonlar:

- **SELECT** — okuma
- **INSERT** — ekleme
- **UPDATE** — güncelleme
- **DELETE** — silme
- **JOIN** — tabloları birleştirme""",
    neden="""Go kodu yazmadan önce SQL'i psql'de test etmek sorgu doğruluğunu hızlandırır. JOIN ile task + assignee tek sorguda gelir.""",
    nasil="""TaskFlow şeması:

```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE tasks (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    status TEXT DEFAULT 'open',
    assignee_id BIGINT REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Temel sorgular:
```sql
-- INSERT
INSERT INTO tasks (title, assignee_id) VALUES ('Fiber öğren', 1) RETURNING *;

-- SELECT
SELECT id, title, status FROM tasks WHERE status = 'open' ORDER BY created_at DESC;

-- UPDATE
UPDATE tasks SET status = 'done' WHERE id = 42;

-- DELETE
DELETE FROM tasks WHERE id = 42;

-- JOIN
SELECT t.id, t.title, u.name AS assignee
FROM tasks t
LEFT JOIN users u ON u.id = t.assignee_id
WHERE t.status = 'open';
```""",
    dene="""1. docker compose postgres'e bağlan.
2. Tabloları oluştur; örnek veri ekle.
3. JOIN sorgusunu çalıştır; sonucu kontrol et.""",
    hatalar=[
        ("SELECT * her yerde", "Sadece gerekli kolonları seç"),
        ("JOIN yerine N+1", "İlişkili veriyi tek sorguda al"),
        ("WHERE'siz UPDATE/DELETE", "Her zaman koşul koy"),
        ("String birleştirme ile SQL", "Parametreli sorgu ($1) kullan"),
    ],
    quiz=[
        ("LEFT JOIN ne zaman?", "Sağ tabloda eşleşme olmasa da sol satırları getir"),
        ("RETURNING ne yapar?", "INSERT/UPDATE sonrası satır döndürür"),
        ("Foreign key faydası?", "Referans bütünlüğü sağlar"),
    ],
    odev="""projects tablosu ekle; tasks.project_id FK ile bağla. 3 tablolu JOIN sorgusu yaz.""",
    next_link="03-02-postgresql-kurulumu-docker-ile.md",
    next_title="Ders 4.3.2 — PostgreSQL Docker",
)

L(
    file="03-02-postgresql-kurulumu-docker-ile.md", num="4.3.2",
    title="PostgreSQL kurulumu (Docker ile)", level="🟡", sure="25 dk", prereq="4.3.1",
    nedir="""TaskFlow geliştirmede PostgreSQL **Docker Compose** ile çalıştırılır — yerel makineye kalıcı kurulum gerekmez.

```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: taskflow
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: taskflow
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```""",
    neden="""Ekip aynı PG sürümünü kullanır. Volume ile veri container yeniden başlatınca korunur. Production'a yakın ortam sağlar.""",
    nasil="""```bash
docker compose up -d postgres
docker compose exec postgres psql -U taskflow -d taskflow -c "SELECT version();"
```

DATABASE_URL:
```
postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable
```

Healthcheck (docker-compose):
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U taskflow"]
  interval: 5s
  timeout: 5s
  retries: 5
```""",
    dene="""1. docker compose up -d
2. psql ile bağlan; \\dt ile tabloları listele
3. Container'ı restart et; verinin kaldığını doğrula""",
    hatalar=[
        ("Şifreyi repo'ya commit", ".env kullan; compose'da env_file"),
        ("Volume olmadan çalışmak", "pgdata volume tanımla"),
        ("Port çakışması", "5432 meşgulsa host port değiştir"),
        ("sslmode=disable production'da", "Prod'da SSL zorunlu"),
    ],
    quiz=[
        ("pgdata volume ne için?", "Veritabanı dosyalarını kalıcı tutar"),
        ("pg_isready ne yapar?", "PostgreSQL'in bağlantı kabul ettiğini kontrol eder"),
        ("Alpine image avantajı?", "Küçük image boyutu"),
    ],
    odev="""docker-compose'a pgAdmin veya adminer ekle (opsiyonel). README'ye kurulum adımlarını yaz.""",
    next_link="03-03-database-sql-pgx-baglanti-pool.md",
    next_title="Ders 4.3.3 — pgx pool",
)

L(
    file="03-03-database-sql-pgx-baglanti-pool.md", num="4.3.3",
    title="database/sql + pgx — bağlantı, pool", level="🟡", sure="30 dk", prereq="4.3.2",
    nedir="""**pgx**, PostgreSQL için yüksek performanslı Go driver'ıdır. `pgxpool` bağlantı havuzu yönetir — her istekte yeni TCP bağlantısı açmaz.

TaskFlow `github.com/jackc/pgx/v5/pgxpool` kullanır.""",
    neden="""Her HTTP isteğinde yeni DB bağlantısı açmak yavaş ve kaynak tüketir. Pool hazır bağlantıları yeniden kullanır.""",
    nasil="""```go
// internal/database/postgres.go
package database

import (
    "context"
    "time"

    "github.com/jackc/pgx/v5/pgxpool"
)

func NewPool(ctx context.Context, url string) (*pgxpool.Pool, error) {
    cfg, err := pgxpool.ParseConfig(url)
    if err != nil {
        return nil, err
    }
    cfg.MaxConns = 20
    cfg.MinConns = 2
    cfg.MaxConnLifetime = time.Hour
    cfg.MaxConnIdleTime = 30 * time.Minute

    pool, err := pgxpool.NewWithConfig(ctx, cfg)
    if err != nil {
        return nil, err
    }
    if err := pool.Ping(ctx); err != nil {
        pool.Close()
        return nil, err
    }
    return pool, nil
}
```

Sorgu:
```go
var title string
err := pool.QueryRow(ctx, `SELECT title FROM tasks WHERE id = $1`, id).Scan(&title)
```""",
    dene="""1. Pool oluştur; Ping başarılı mı kontrol et.
2. 10 paralel goroutine ile QueryRow çalıştır.
3. Yanlış URL ile hata mesajını incele.""",
    hatalar=[
        ("pool.Close unutmak", "defer pool.Close() main'de"),
        ("Context kullanmamak", "QueryRow(ctx, ...) timeout için"),
        ("Her sorguda pool.New", "Tek pool uygulama boyunca"),
        ("Scan tip uyumsuzluğu", "Kolon tipleri Go değişkenleriyle eşleşmeli"),
    ],
    quiz=[
        ("Pool ne sağlar?", "Bağlantı yeniden kullanımı ve sınır"),
        ("$1 placeholder neden?", "SQL injection önleme"),
        ("Ping ne zaman?", "Başlangıçta bağlantı doğrulama"),
    ],
    odev="""Health endpoint'e DB ping ekle: SELECT 1 başarısızsa 503 dönsün.""",
    next_link="03-04-migration-golang-migrate-veya-goose.md",
    next_title="Ders 4.3.4 — Migration",
)

L(
    file="03-04-migration-golang-migrate-veya-goose.md", num="4.3.4",
    title="Migration: golang-migrate veya goose", level="🟡", sure="30 dk", prereq="4.3.3",
    nedir="""**Migration**, veritabanı şema değişikliklerini versiyonlu SQL dosyalarıyla yönetir.

```
migrations/
├── 000001_create_users.up.sql
├── 000001_create_users.down.sql
├── 000002_create_tasks.up.sql
└── 000002_create_tasks.down.sql
```""",
    neden="""Manuel ALTER TABLE ekip ve ortamlar arasında kaybolur. Migration dosyaları git'te; CI/CD otomatik uygular.""",
    nasil="""```sql
-- migrations/000001_create_users.up.sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- migrations/000001_create_users.down.sql
DROP TABLE IF EXISTS users;
```

golang-migrate:
```bash
go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
migrate -path migrations -database "$DATABASE_URL" up
migrate -path migrations -database "$DATABASE_URL" down 1
```

Makefile:
```makefile
migrate:
	migrate -path migrations -database "$(DATABASE_URL)" up
```""",
    dene="""1. İlk migration'ı yaz ve up uygula.
2. \\dt ile tabloyu gör.
3. down 1 ile geri al; tekrar up.""",
    hatalar=[
        ("Down migration yazmamak", "Geri alma için down.sql şart"),
        ("Migration'ı manuel prod'da çalıştırmak", "CI/CD pipeline'a ekle"),
        ("Veri migration'ını schema ile karıştırmak", "Ayrı dosya/adım"),
        ("Çakışan versiyon numarası", "Sıralı numara; ekip koordinasyonu"),
    ],
    quiz=[
        ("up vs down?", "up uygular; down geri alır"),
        ("Migration neden git'te?", "Şema değişikliği kod review'dan geçer"),
        ("goose alternatifi?", "Go tabanlı migration aracı"),
    ],
    odev="""tasks tablosu migration'ı yaz; status enum CHECK constraint ekle. make migrate hedefi çalışsın.""",
    next_link="03-05-repository-pattern-sql-sorgulari.md",
    next_title="Ders 4.3.5 — Repository pattern",
)

L(
    file="03-05-repository-pattern-sql-sorgulari.md", num="4.3.5",
    title="Repository pattern — SQL sorguları", level="🟡", sure="35 dk", prereq="4.3.4",
    nedir="""**Repository**, veri erişim kodunu tek pakette toplar. Service SQL bilmez; arayüz üzerinden konuşur.

TaskFlow: `TaskRepository` interface + `PostgresTaskRepo` implementasyonu.""",
    neden="""SQL dağılırsa değişiklik zorlaşır. Testte mock repo kullanılır. Yarın read replica veya farklı DB'ye geçiş service'i etkilemez.""",
    nasil="""```go
// internal/repository/task_repo.go
type Task struct {
    ID        int64     `json:"id"`
    Title     string    `json:"title"`
    Status    string    `json:"status"`
    CreatedAt time.Time `json:"created_at"`
}

var ErrNotFound = errors.New("kayit bulunamadi")

type TaskRepository interface {
    Insert(ctx context.Context, title string) (*Task, error)
    GetByID(ctx context.Context, id int64) (*Task, error)
    List(ctx context.Context, limit, offset int) ([]Task, error)
}

type PostgresTaskRepo struct { pool *pgxpool.Pool }

func (r *PostgresTaskRepo) GetByID(ctx context.Context, id int64) (*Task, error) {
    var t Task
    err := r.pool.QueryRow(ctx,
        `SELECT id, title, status, created_at FROM tasks WHERE id = $1 AND deleted_at IS NULL`, id,
    ).Scan(&t.ID, &t.Title, &t.Status, &t.CreatedAt)
    if errors.Is(err, pgx.ErrNoRows) {
        return nil, ErrNotFound
    }
    return &t, err
}
```""",
    dene="""1. TaskRepository arayüzünü tamamla.
2. Integration test: gerçek DB'ye Insert + GetByID.
3. ErrNotFound'u handler'da 404'e map et.""",
    hatalar=[
        ("Repository'de HTTP status", "Sadece domain error döndür"),
        ("SELECT * Scan", "Explicit kolon listesi"),
        ("ErrNoRows'u ignore", "ErrNotFound'a çevir"),
        ("Context skip", "Tüm metotlara ctx geçir"),
    ],
    quiz=[
        ("Repository neden interface?", "Mock ve alternatif implementasyon"),
        ("pgx.ErrNoRows ne?", "Sorgu sonuç dönmedi"),
        ("SQL nerede yaşar?", "Yalnızca repository implementasyonunda"),
    ],
    odev="""UserRepository yaz: FindByEmail, Insert. Duplicate email için özel error tipi tanımla.""",
    next_link="03-06-transaction-begin-commit-rollback.md",
    next_title="Ders 4.3.6 — Transaction",
)

L(
    file="03-06-transaction-begin-commit-rollback.md", num="4.3.6",
    title="Transaction: Begin, Commit, Rollback", level="🟡", sure="30 dk", prereq="4.3.5",
    nedir="""**Transaction**, birden fazla SQL işlemini atomik yapar — hepsi başarılı veya hiçbiri.

TaskFlow örneği: görev oluştur + aktivite logu kaydı tek transaction'da.""",
    neden="""İlk INSERT başarılı, ikinci fail olursa yarım veri kalır. Transaction ACID garantisi verir.""",
    nasil="""```go
func (r *PostgresTaskRepo) CreateWithLog(ctx context.Context, title string, userID int64) (*Task, error) {
    tx, err := r.pool.Begin(ctx)
    if err != nil {
        return nil, err
    }
    defer tx.Rollback(ctx) // commit olmazsa geri al

    var t Task
    err = tx.QueryRow(ctx,
        `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title, status, created_at`, title,
    ).Scan(&t.ID, &t.Title, &t.Status, &t.CreatedAt)
    if err != nil {
        return nil, err
    }

    _, err = tx.Exec(ctx,
        `INSERT INTO activity_logs (user_id, action, task_id) VALUES ($1, 'create', $2)`,
        userID, t.ID,
    )
    if err != nil {
        return nil, err
    }

    if err := tx.Commit(ctx); err != nil {
        return nil, err
    }
    return &t, nil
}
```""",
    dene="""1. Transaction ile iki INSERT yaz.
2. İkinci INSERT'i bilerek boz; hiçbir satır kalmadığını doğrula.
3. defer Rollback pattern'ini incele.""",
    hatalar=[
        ("Commit unutmak", "defer Rollback + başarıda Commit"),
        ("Uzun transaction", "Kısa tut; lock süresini azalt"),
        ("Transaction içinde HTTP çağrısı", "Sadece DB işlemleri"),
        ("Nested transaction karmaşası", "pgx savepoint veya tek tx"),
    ],
    quiz=[
        ("defer Rollback neden güvenli?", "Commit sonrası Rollback no-op"),
        ("ACID ne?", "Atomicity, Consistency, Isolation, Durability"),
        ("Ne zaman transaction?", "Birden fazla yazma atomik olmalıysa"),
    ],
    odev="""Transfer benzeri: task assignee değiştir + log — tek transaction. Test: hata durumunda rollback.""",
    next_link="03-07-sqlc-sql-den-tip-guvenli-go-kodu.md",
    next_title="Ders 4.3.7 — sqlc",
)

L(
    file="03-07-sqlc-sql-den-tip-guvenli-go-kodu.md", num="4.3.7",
    title="sqlc — SQL'den tip güvenli Go kodu", level="🟡", sure="35 dk", prereq="4.3.6",
    nedir="""**sqlc**, SQL dosyalarını okuyup tip güvenli Go repository kodu üretir. Runtime ORM değil; compile-time code generation.

```
queries/tasks.sql  →  internal/db/tasks.sql.go (generated)
```""",
    neden="""El yazımı Scan hataları compile time'da yakalanır. SQL açık kalır; GORM magic query yok.""",
    nasil="""```yaml
# sqlc.yaml
version: "2"
sql:
  - engine: "postgresql"
    queries: "queries/"
    schema: "migrations/"
    gen:
      go:
        package: "db"
        out: "internal/db"
```

```sql
-- queries/tasks.sql
-- name: GetTask :one
SELECT id, title, status, created_at FROM tasks
WHERE id = $1 AND deleted_at IS NULL;

-- name: CreateTask :one
INSERT INTO tasks (title) VALUES ($1)
RETURNING id, title, status, created_at;
```

```bash
sqlc generate
```

Kullanım:
```go
queries := db.New(pool)
task, err := queries.GetTask(ctx, 42)
```""",
    dene="""1. sqlc kur; queries/tasks.sql yaz.
2. sqlc generate çalıştır.
3. Üretilen kodu repository'de kullan.""",
    hatalar=[
        ("Generated kodu elle edit", "sqlc regenerate ile güncelle"),
        ("Schema sync eksik", "migrations/ sqlc schema kaynağı"),
        ("sqlc + raw SQL karışık", "Tutarlı strateji seç"),
        ("Generate'i CI'da unutmak", "make generate hedefi"),
    ],
    quiz=[
        ("sqlc ORM mü?", "Hayır; SQL'den Go kodu üretir"),
        (":one :many ne?", "Dönüş satır sayısı hint'i"),
        ("Avantaj?", "Tip güvenliği ve explicit SQL"),
    ],
    odev="""TaskFlow task sorgularını sqlc'ye taşı; Makefile'a sqlc generate ekle.""",
    next_link="03-08-ent-schema-first-orm-alternatif.md",
    next_title="Ders 4.3.8 — ent ORM",
)

L(
    file="03-08-ent-schema-first-orm-alternatif.md", num="4.3.8",
    title="ent — schema-first ORM (alternatif)", level="🟡", sure="35 dk", prereq="4.3.7",
    nedir="""**ent** (Facebook), Go schema-first ORM'dir. Entity şeması Go kodu; migration ve CRUD codegen üretir.

TaskFlow alternatif stack: pgx+sqlc yerine ent — ekip tercihine bağlı.""",
    neden="""Karmaşık ilişkiler (edge) ve graph traversal ent'te kolay. Tip güvenli query builder sunar. sqlc'den farklı: schema Go'da tanımlanır.""",
    nasil="""```go
// ent/schema/task.go
package schema

import (
    "entgo.io/ent"
    "entgo.io/ent/schema/field"
)

type Task struct { ent.Schema }

func (Task) Fields() []ent.Field {
    return []ent.Field{
        field.String("title").NotEmpty(),
        field.String("status").Default("open"),
    }
}
```

```bash
go run -mod=mod entgo.io/ent/cmd/ent generate ./ent/schema
```

Kullanım:
```go
client, _ := ent.Open("postgres", dsn)
task, err := client.Task.Create().SetTitle("Fiber").Save(ctx)
tasks, err := client.Task.Query().Where(task.StatusEQ("open")).All(ctx)
```""",
    dene="""1. ent init; Task entity tanımla.
2. generate + migrate.
3. Create/Query dene; sqlc ile karşılaştır.""",
    hatalar=[
        ("ent + raw SQL karışık", "Strateji seç; ikisini bilinçli kullan"),
        ("Schema değişince regenerate unutmak", "ent generate CI'da"),
        ("Küçük projede ent ağırlığı", "Basit CRUD'da sqlc yeterli olabilir"),
        ("Edge tanımını atlama", "İlişkiler schema'da explicit"),
    ],
    quiz=[
        ("ent schema-first ne demek?", "Şema Go kodunda; SQL codegen"),
        ("sqlc vs ent?", "sqlc SQL yazarsın; ent Go schema yazarsın"),
        ("Ne zaman ent?", "Karmaşık ilişki graph'ları"),
    ],
    odev="""Task-User ilişkisini ent edge ile kur; assigned tasks query yaz.""",
    next_link="03-09-connection-pool-ayarlari.md",
    next_title="Ders 4.3.9 — Connection pool",
)

L(
    file="03-09-connection-pool-ayarlari.md", num="4.3.9",
    title="Connection pool ayarları", level="🟡", sure="25 dk", prereq="4.3.8",
    nedir="""pgxpool **MaxConns**, **MinConns**, **MaxConnLifetime** ile havuz davranışını ayarlar.

TaskFlow varsayılan: MaxConns=20, MinConns=2 — trafiğe göre tune edilir.""",
    neden="""MaxConns çok yüksekse PostgreSQL max_connections aşılır. Çok düşükse istekler bekler. Lifetime eski bağlantıları yeniler (LB failover).""",
    nasil="""```go
cfg, _ := pgxpool.ParseConfig(databaseURL)
cfg.MaxConns = int32(cfgFromEnv("DB_MAX_CONNS", 20))
cfg.MinConns = int32(cfgFromEnv("DB_MIN_CONNS", 2))
cfg.MaxConnLifetime = time.Hour
cfg.MaxConnIdleTime = 30 * time.Minute
cfg.HealthCheckPeriod = time.Minute

pool, _ := pgxpool.NewWithConfig(ctx, cfg)
```

İzleme:
```go
stat := pool.Stat()
log.Printf("pool: acquired=%d idle=%d total=%d",
    stat.AcquiredConns(), stat.IdleConns(), stat.TotalConns())
```""",
    dene="""1. MaxConns=2 yap; 10 paralel sorgu at; bekleme gözlemle.
2. pool.Stat() logla.
3. PostgreSQL max_connections değerini kontrol et.""",
    hatalar=[
        ("Default pool sınırsız sanmak", "MaxConns explicit ayarla"),
        ("Prod'da dev ayarı", "Ortama göre config"),
        ("Pool stat izlememek", "Metrics'e ekle"),
        ("Her replica için aynı MaxConns", "Toplam bağlantıyı hesapla"),
    ],
    quiz=[
        ("MaxConns ne sınırlar?", "Eşzamanlı açık bağlantı sayısı"),
        ("MinConns neden?", "Soğuk başlangıç gecikmesini azaltır"),
        ("MaxConnLifetime?", "Eski bağlantıları periyodik yeniler"),
    ],
    odev="""Load test (vegeta/k6) ile pool stat logla; optimal MaxConns tahmini yap.""",
    next_link="03-10-n-1-sorgu-problemi-ve-cozumu.md",
    next_title="Ders 4.3.10 — N+1 problemi",
)

L(
    file="03-10-n-1-sorgu-problemi-ve-cozumu.md", num="4.3.10",
    title="N+1 sorgu problemi ve çözümü", level="🟡", sure="30 dk", prereq="4.3.9",
    nedir="""**N+1 problemi:** 1 sorgu liste getirir, N sorgu her satır için ilişkili veri çeker.

TaskFlow: 20 task listele + her biri için assignee GET → 21 sorgu.""",
    neden="""Performans çöker; DB yükü artar. Kullanıcı sayısı arttıkça latency lineer büyür.""",
    nasil="""Kötü:
```go
tasks, _ := repo.ListTasks(ctx)
for i := range tasks {
    tasks[i].Assignee, _ = repo.GetUser(ctx, tasks[i].AssigneeID) // N sorgu!
}
```

İyi — JOIN:
```go
rows, _ := pool.Query(ctx, `
    SELECT t.id, t.title, u.id, u.name
    FROM tasks t
    LEFT JOIN users u ON u.id = t.assignee_id
    WHERE t.deleted_at IS NULL
    LIMIT $1 OFFSET $2`, limit, offset)
```

İyi — IN batch:
```go
users, _ := repo.GetUsersByIDs(ctx, assigneeIDs) // tek sorgu
userMap := map[int64]User{}
for _, u := range users { userMap[u.ID] = u }
```""",
    dene="""1. N+1 kod yaz; pgx log veya EXPLAIN ANALYZE ile sorgu sayısını say.
2. JOIN versiyonuna geç; karşılaştır.
3. 100 task listesinde süre farkını ölç.""",
    hatalar=[
        ("ORM lazy load farkında olmamak", "Log/trace ile sorgu sayısını izle"),
        ("Her ilişki için JOIN cartesian", "Dikkatli join veya batch"),
        ("Cache olmadan tekrar tekrar user çekmek", "Redis cache (4.4)"),
        ("N+1'i test ortamında fark etmemek", "Integration test + query count"),
    ],
    quiz=[
        ("N+1 nasıl oluşur?", "Döngüde her kayıt için ayrı sorgu"),
        ("JOIN çözümü?", "Tek sorguda ilişkili veri"),
        ("IN batch ne zaman?", "Çok kolon JOIN karmaşıksa"),
    ],
    odev="""Task list endpoint'ini JOIN ile optimize et; önce/sonra sorgu sayısı raporu yaz.""",
    next_link="03-11-soft-delete-pattern.md",
    next_title="Ders 4.3.11 — Soft delete",
)

L(
    file="03-11-soft-delete-pattern.md", num="4.3.11",
    title="Soft delete pattern", level="🟡", sure="25 dk", prereq="4.3.10",
    nedir="""**Soft delete**, kaydı fiziksel silmek yerine `deleted_at` timestamp işaretler.

```sql
ALTER TABLE tasks ADD COLUMN deleted_at TIMESTAMPTZ;
-- DELETE yerine:
UPDATE tasks SET deleted_at = NOW() WHERE id = $1;
-- Okuma:
SELECT * FROM tasks WHERE deleted_at IS NULL;
```""",
    neden="""Yanlışlıkla silinen task geri getirilebilir. Audit ve compliance için geçmiş korunur. FK cascade sorunları azalır.""",
    nasil="""```go
func (r *PostgresTaskRepo) Delete(ctx context.Context, id int64) error {
    tag, err := r.pool.Exec(ctx,
        `UPDATE tasks SET deleted_at = NOW() WHERE id = $1 AND deleted_at IS NULL`, id)
    if err != nil {
        return err
    }
    if tag.RowsAffected() == 0 {
        return ErrNotFound
    }
    return nil
}

func (r *PostgresTaskRepo) List(ctx context.Context, limit, offset int) ([]Task, error) {
    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE deleted_at IS NULL
         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)
    // ...
}
```

Partial index:
```sql
CREATE INDEX idx_tasks_active ON tasks (id) WHERE deleted_at IS NULL;
```""",
    dene="""1. deleted_at kolonu migration ekle.
2. Delete sonrası GET → 404.
3. DB'de satırın durduğunu psql ile gör.""",
    hatalar=[
        ("WHERE deleted_at IS NULL unutmak", "Tüm SELECT'lere ekle"),
        ("Unique constraint soft delete çakışması", "Partial unique index kullan"),
        ("Soft delete + hard delete karışıklığı", "Politika net olsun"),
        ("deleted_at index yok", "Performans için partial index"),
    ],
    quiz=[
        ("Soft delete vs hard delete?", "Soft: işaretle; hard: satır sil"),
        ("Partial index faydası?", "Sadece aktif kayıtları indeksler"),
        ("Restore nasıl?", "deleted_at = NULL yap"),
    ],
    odev="""Soft delete + Restore endpoint (admin): PATCH /v1/tasks/:id/restore.""",
    next_link="03-12-index-ve-sorgu-optimizasyonu-temel.md",
    next_title="Ders 4.3.12 — Index optimizasyonu",
)

L(
    file="03-12-index-ve-sorgu-optimizasyonu-temel.md", num="4.3.12",
    title="Index ve sorgu optimizasyonu (temel)", level="🟡", sure="30 dk", prereq="4.3.11",
    nedir="""**Index**, sorgu hızlandıran B-tree yapısıdır. Sık filtrelenen/sıralanan kolonlara index eklenir.

```sql
CREATE INDEX idx_tasks_status_created ON tasks (status, created_at DESC)
WHERE deleted_at IS NULL;

EXPLAIN ANALYZE
SELECT id, title FROM tasks
WHERE status = 'open' AND deleted_at IS NULL
ORDER BY created_at DESC LIMIT 20;
```""",
    neden="""Milyon satırda seq scan saniyeler sürer; index ms seviyesine indirir. Yanlış index yazma/okuma maliyetini artırır.""",
    nasil="""```sql
-- Sık sorgu: assignee'ye göre açık tasklar
CREATE INDEX idx_tasks_assignee_status ON tasks (assignee_id, status)
WHERE deleted_at IS NULL;

-- Email lookup (login)
CREATE UNIQUE INDEX idx_users_email ON users (email) WHERE deleted_at IS NULL;
```

Go tarafında gereksiz kolon seçme:
```go
// Kötü: SELECT *
// İyi:
`SELECT id, title, status FROM tasks WHERE id = $1`
```

Vacuum/analyze (ops):
```sql
ANALYZE tasks;
```""",
    dene="""1. EXPLAIN ANALYZE index öncesi/sonrası karşılaştır.
2. \\d tasks ile index listesini gör.
3. Unused index araştır (pg_stat_user_indexes).""",
    hatalar=[
        ("Her kolona index", "Yazma yavaşlar; seçici ol"),
        ("EXPLAIN kullanmamak", "Planı görmeden optimize etme"),
        ("Index'e uymayan ORDER BY", "Index kolon sırasına dikkat"),
        ("LIKE '%x%' index beklentisi", "Leading wildcard index kullanamaz"),
    ],
    quiz=[
        ("EXPLAIN ANALYZE ne gösterir?", "Sorgu planı ve gerçek süre"),
        ("Composite index sırası?", "Eşitlik filtresi önce, range sonra"),
        ("Partial index ne?", "WHERE koşullu alt küme indeksi"),
    ],
    odev="""TaskFlow slow query logla; en yavaş 3 sorgu için EXPLAIN raporu ve index önerisi yaz.""",
    next_link="04-01-redis-kurulumu-docker.md",
    next_title="Ders 4.4.1 — Redis kurulumu",
)

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.4 — Redis
# ═══════════════════════════════════════════════════════════════════

L(
    file="04-01-redis-kurulumu-docker.md", num="4.4.1",
    title="Redis kurulumu (Docker)", level="🟡", sure="20 dk", prereq="4.3.12",
    nedir="""**Redis**, bellek içi key-value store'dur. TaskFlow'da cache, session, rate limit için kullanılır.

Docker Compose:
```yaml
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redisdata:/data
    command: redis-server --appendonly yes
volumes:
  redisdata:
```""",
    neden="""PostgreSQL disk tabanlıdır; sık okunan veri için yavaş. Redis ms altı latency ile cache katmanı sağlar.""",
    nasil="""```bash
docker compose up -d redis
docker compose exec redis redis-cli ping
# PONG

docker compose exec redis redis-cli SET taskflow:ping ok EX 60
docker compose exec redis redis-cli GET taskflow:ping
```

REDIS_URL:
```
redis://localhost:6379/0
```

Healthcheck:
```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 5s
```""",
    dene="""1. Redis container başlat.
2. redis-cli ile SET/GET dene.
3. Container restart; AOF ile veri kalıyor mu kontrol et.""",
    hatalar=[
        ("Redis'i production'da şifresiz bırakmak", "requirepass veya ACL"),
        ("6379'i public açmak", "Sadece internal network"),
        ("Persistence ihtiyacını yok saymak", "AOF/RDB stratejisi belirle"),
        ("Key namespace kullanmamak", "taskflow: prefix"),
    ],
    quiz=[
        ("Redis ne tür veri store?", "In-memory key-value"),
        ("appendonly ne?", "AOF persistence modu"),
        ("DB 0 ne?", "Varsayılan Redis logical database"),
    ],
    odev="""docker-compose redis servisine healthcheck ve volume ekle; README'ye redis-cli komutlarını yaz.""",
    next_link="04-02-go-redis-client.md",
    next_title="Ders 4.4.2 — go-redis",
)

L(
    file="04-02-go-redis-client.md", num="4.4.2",
    title="go-redis client", level="🟡", sure="25 dk", prereq="4.4.1",
    nedir="""**go-redis/v9**, Go için resmi Redis client'ıdır. Connection pool, context, cluster desteği sunar.

TaskFlow `github.com/redis/go-redis/v9` kullanır.""",
    neden="""HTTP handler'dan doğrudan redis-cli çağrılamaz. Typed Go client ile Get/Set/Del operasyonları güvenli yapılır.""",
    nasil="""```go
// internal/cache/redis.go
package cache

import (
    "context"
    "github.com/redis/go-redis/v9"
)

func NewRedis(url string) (*redis.Client, error) {
    opt, err := redis.ParseURL(url)
    if err != nil {
        return nil, err
    }
    client := redis.NewClient(opt)
    if err := client.Ping(context.Background()).Err(); err != nil {
        return nil, err
    }
    return client, nil
}

// Kullanım
func Example(ctx context.Context, rdb *redis.Client) error {
    return rdb.Set(ctx, "taskflow:task:42", `{"title":"Fiber"}`, 0).Err()
}

val, err := rdb.Get(ctx, "taskflow:task:42").Result()
if err == redis.Nil {
    // cache miss
}
```""",
    dene="""1. NewRedis helper yaz; main'de bağlan.
2. Set/Get/Delete döngüsünü test et.
3. redis.Nil cache miss'i handle et.""",
    hatalar=[
        ("context.Background her yerde", "Request ctx ile timeout"),
        ("redis.Nil'i error sanmak", "Cache miss normal durum"),
        ("Client Close unutmak", "defer rdb.Close() shutdown'da"),
        ("Key prefix olmadan isim", "taskflow: namespace"),
    ],
    quiz=[
        ("redis.Nil ne?", "Key bulunamadı (cache miss)"),
        ("ParseURL ne yapar?", "REDIS_URL'den option üretir"),
        ("Ping neden?", "Başlangıçta bağlantı doğrulama"),
    ],
    odev="""Redis client'ı DI ile service'e enjekte et; health check'e redis ping ekle.""",
    next_link="04-03-cache-aside-pattern.md",
    next_title="Ders 4.4.3 — Cache-aside",
)

L(
    file="04-03-cache-aside-pattern.md", num="4.4.3",
    title="Cache-aside pattern", level="🟡", sure="30 dk", prereq="4.4.2",
    nedir="""**Cache-aside:** Uygulama önce cache'e bakar; yoksa DB'den okur ve cache'e yazar.

```
GET task/42:
  1. Redis GET taskflow:task:42
  2. miss → PostgreSQL SELECT
  3. Redis SET + TTL
  4. döndür
```""",
    neden="""Sık okunan task detayı DB yükünü %90 azaltabilir. Cache-aside en yaygın ve anlaşılır pattern'dir.""",
    nasil="""```go
func (s *TaskService) GetByID(ctx context.Context, id int64) (*repository.Task, error) {
    key := fmt.Sprintf("taskflow:task:%d", id)

    if val, err := s.rdb.Get(ctx, key).Result(); err == nil {
        var t repository.Task
        if json.Unmarshal([]byte(val), &t) == nil {
            return &t, nil
        }
    }

    task, err := s.repo.GetByID(ctx, id)
    if err != nil {
        return nil, err
    }

    if b, err := json.Marshal(task); err == nil {
        _ = s.rdb.Set(ctx, key, b, 5*time.Minute).Err()
    }
    return task, nil
}

func (s *TaskService) Update(ctx context.Context, id int64, title string) (*repository.Task, error) {
    task, err := s.repo.Update(ctx, id, title)
    if err != nil {
        return nil, err
    }
    _ = s.rdb.Del(ctx, fmt.Sprintf("taskflow:task:%d", id)).Err()
    return task, nil
}
```""",
    dene="""1. İlk GET → DB log; ikinci GET → cache hit.
2. Update sonrası cache invalidate.
3. TTL dolunca yeniden DB'den yükle.""",
    hatalar=[
        ("Invalidate unutmak", "Update/Delete'te cache sil"),
        ("TTL olmadan cache", "Stale data riski"),
        ("Cache failure'da 500", "Redis down → DB fallback"),
        ("Büyük objeleri cache'lemek", "Boyut limiti koy"),
    ],
    quiz=[
        ("Cache-aside akışı?", "Read cache → miss DB → write cache"),
        ("Invalidate ne zaman?", "Veri değişince"),
        ("Redis down olursa?", "DB'den oku; degrade gracefully"),
    ],
    odev="""TaskService'e cache-aside ekle; log'da cache hit/miss say.""",
    next_link="04-04-fiber-cache-middleware-redis-storage.md",
    next_title="Ders 4.4.4 — Fiber cache middleware",
)

L(
    file="04-04-fiber-cache-middleware-redis-storage.md", num="4.4.4",
    title="Fiber cache middleware + Redis storage", level="🟡", sure="30 dk", prereq="4.4.3",
    nedir="""Fiber **cache middleware**, GET yanıtlarını otomatik cache'ler. Redis storage ile multi-instance paylaşımlı cache olur.

TaskFlow: public task listesi kısa süre cache'lenebilir.""",
    neden="""Handler seviyesinde manuel cache tekrarlıdır. Middleware ile route bazlı TTL tanımlanır.""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3/middleware/cache"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host:     "localhost",
    Port:     6379,
    Database: 0,
    Prefix:   "taskflow:http:",
})

app.Use(cache.New(cache.Config{
    Storage:      store,
    Expiration:   30 * time.Second,
    CacheControl: true,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.Method() + c.Path() + c.Request().URI().QueryString()
    },
}))

// Sadece belirli route
app.Get("/v1/tasks/public", cache.New(cache.Config{
    Storage:    store,
    Expiration: 60 * time.Second,
}), taskH.ListPublic)
```""",
    dene="""1. GET /v1/tasks/public iki kez çağır; ikincisi hızlı mı?
2. POST sonrası cache invalidation gözlemle.
3. Farklı query string farklı cache key.""",
    hatalar=[
        ("POST/PUT cache'lemek", "Sadece idempotent GET"),
        ("Auth'lu yanıtı global cache", "Kullanıcı bazlı key veya cacheleme"),
        ("In-memory cache multi-pod'da", "Redis storage kullan"),
        ("Çok uzun TTL", "Stale list riski"),
    ],
    quiz=[
        ("KeyGenerator ne?", "Cache key'i istekten üretir"),
        ("Neden Redis storage?", "Pod'lar arası paylaşım"),
        ("Cache-Control header?", "CDN/browser hint"),
    ],
    odev="""Public task list route'una 60s cache middleware ekle; X-Cache-Hit custom header ile hit göster.""",
    next_link="04-05-session-store-olarak-redis.md",
    next_title="Ders 4.4.5 — Session store",
)

L(
    file="04-05-session-store-olarak-redis.md", num="4.4.5",
    title="Session store olarak Redis", level="🟡", sure="30 dk", prereq="4.4.4",
    nedir="""**Session**, kullanıcı oturum verisini sunucu tarafında saklar. Redis store ile stateless API pod'ları session paylaşır.

TaskFlow admin paneli veya OAuth flash mesajları için session kullanılabilir.""",
    neden="""In-memory session tek pod'da kalır; load balancer arkasında kaybolur. Redis merkezi session store'dur.""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3/middleware/session"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host: "localhost", Port: 6379, Prefix: "taskflow:session:",
})

sess := session.New(session.Config{
    Storage:    store,
    CookieName: "tf_sid",
    Expiration: 24 * time.Hour,
})

app.Post("/login-form", func(c fiber.Ctx) error {
    s := sess.Get(c)
    s.Set("user_id", 42)
    if err := s.Save(); err != nil {
        return err
    }
    return c.Redirect().To("/dashboard")
})

app.Get("/dashboard", func(c fiber.Ctx) error {
    s := sess.Get(c)
    uid := s.Get("user_id")
    if uid == nil {
        return c.Redirect().To("/login")
    }
    return c.JSON(fiber.Map{"user_id": uid})
})
```""",
    dene="""1. Session set/get dene.
2. Cookie tf_sid tarayıcıda görünsün.
3. redis-cli KEYS taskflow:session:* ile session key.""",
    hatalar=[
        ("JWT API'de session zorlamak", "SPA API genelde JWT; session web UI"),
        ("Session'da hassas veri", "Minimal data; token değil user_id"),
        ("Secure/HttpOnly cookie unutmak", "Production cookie flags"),
        ("Session fixation", "Login sonrası session regenerate"),
    ],
    quiz=[
        ("Session vs JWT?", "Session sunucuda; JWT istemcide taşınır"),
        ("Redis store faydası?", "Multi-instance paylaşım"),
        ("Expiration ne?", "Session TTL"),
    ],
    odev="""Flash mesaj pattern: session.Set('flash', msg) + redirect; bir sonraki GET'te oku ve sil.""",
    next_link="04-06-rate-limiter-store-olarak-redis.md",
    next_title="Ders 4.4.6 — Rate limiter",
)

L(
    file="04-06-rate-limiter-store-olarak-redis.md", num="4.4.6",
    title="Rate limiter store olarak Redis", level="🟡", sure="25 dk", prereq="4.4.5",
    nedir="""**Rate limiting**, istemci/IP başına istek sayısını sınırlar. Redis store ile tüm pod'lar aynı sayacı görür.

TaskFlow: login endpoint brute-force koruması — 5 istek/dk/IP.""",
    neden="""DDoS ve credential stuffing saldırılarını yavaşlatır. API adil kullanım sağlar.""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3/middleware/limiter"
    redisStorage "github.com/gofiber/storage/redis/v3"
)

store := redisStorage.New(redisStorage.Config{
    Host: "localhost", Port: 6379, Prefix: "taskflow:rl:",
})

app.Use(limiter.New(limiter.Config{
    Storage:    store,
    Max:        100,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return c.IP()
    },
}))

app.Post("/v1/auth/login", limiter.New(limiter.Config{
    Storage:    store,
    Max:        5,
    Expiration: 1 * time.Minute,
    KeyGenerator: func(c fiber.Ctx) string {
        return "login:" + c.IP()
    },
}), authH.Login)
```""",
    dene="""1. Login'e 6 hızlı istek → 429 Too Many Requests.
2. 1 dk bekle; tekrar dene.
3. Retry-After header kontrol et.""",
    hatalar=[
        ("In-memory limiter multi-pod", "Redis store şart"),
        ("Tüm API'ye agresif limit", "Route bazlı farklı limit"),
        ("IP behind proxy yanlış", "X-Forwarded-For trusted proxy"),
        ("429 mesajı belirsiz", "Retry-After ve envelope"),
    ],
    quiz=[
        ("429 ne?", "Too Many Requests"),
        ("KeyGenerator IP neden?", "IP bazlı throttle"),
        ("Redis store neden?", "Distributed counter"),
    ],
    odev="""Authenticated user için user_id bazlı rate limit; anonymous için IP bazlı.""",
    next_link="04-07-ttl-ve-invalidation-stratejileri.md",
    next_title="Ders 4.4.7 — TTL stratejileri",
)

L(
    file="04-07-ttl-ve-invalidation-stratejileri.md", num="4.4.7",
    title="TTL ve invalidation stratejileri", level="🟡", sure="25 dk", prereq="4.4.6",
    nedir="""**TTL** (Time To Live), cache key'in otomatik silinme süresidir. **Invalidation** veri değişince cache'i temizlemedir.

Stratejiler:
- **TTL-only:** Basit; stale riski TTL kadar
- **Write-through invalidation:** Update'te key sil
- **Tag/pattern invalidation:** `taskflow:list:*` toplu sil""",
    neden="""Sonsuz TTL stale data; sıfır TTL cache faydasız yok. Doğru denge iş kuralına bağlı.""",
    nasil="""```go
const (
    TaskDetailTTL = 5 * time.Minute
    TaskListTTL   = 30 * time.Second
)

func (s *TaskService) invalidateTask(ctx context.Context, id int64) {
    pipe := s.rdb.Pipeline()
    pipe.Del(ctx, fmt.Sprintf("taskflow:task:%d", id))
    pipe.Del(ctx, "taskflow:tasks:list:page:1") // basit invalidation
    _, _ = pipe.Exec(ctx)
}

// Pattern delete (dikkatli — production'da SCAN kullan)
func (s *TaskService) invalidateAllLists(ctx context.Context) {
    iter := s.rdb.Scan(ctx, 0, "taskflow:tasks:list:*", 100).Iterator()
    for iter.Next(ctx) {
        _ = s.rdb.Del(ctx, iter.Val()).Err()
    }
}
```""",
    dene="""1. Task detail 5dk TTL; list 30s TTL ayarla.
2. Task update → detail + list invalidate.
3. TTL dolmadan update; eski veri dönmediğini doğrula.""",
    hatalar=[
        ("KEYS * production'da", "SCAN iterator kullan"),
        ("Invalidate unutulan write path", "Tüm CUD operasyonlarında cache temizle"),
        ("Çok kısa TTL DB yükü", "Hit rate ölç; tune et"),
        ("Cache stampede", "Singleflight veya lock"),
    ],
    quiz=[
        ("TTL-only risk?", "Güncelleme TTL'e kadar gecikebilir"),
        ("Pipeline faydası?", "Birden fazla Redis komutu tek round-trip"),
        ("Cache stampede?", "Aynı key için eşzamanlı DB flood"),
    ],
    odev="""Cache metrics: hit rate, miss rate logla. TTL ve invalidation stratejini README'de dokümante et.""",
    next_link="05-01-kayit-register-parola-hash-bcrypt-argon2.md",
    next_title="Ders 4.5.1 — Kayıt ve bcrypt",
)

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.5 — Auth (JWT, bcrypt, RBAC) — 🔴
# ═══════════════════════════════════════════════════════════════════

L(
    file="05-01-kayit-register-parola-hash-bcrypt-argon2.md", num="4.5.1",
    title="Kayıt (register) — parola hash (bcrypt/argon2)", level="🔴", sure="40 dk", prereq="4.4.7",
    nedir="""Parola **asla düz metin** saklanmaz. **bcrypt** veya **argon2** ile hash'lenir.

TaskFlow register akışı:
1. Email + password al
2. Validate
3. bcrypt hash
4. DB'ye password_hash kaydet""",
    neden="""DB sızıntısında düz parola felaket. bcrypt yavaş hash ile brute-force zorlaşır. argon2 modern alternatif (memory-hard).""",
    nasil="""```go
import "golang.org/x/crypto/bcrypt"

const bcryptCost = 12

func HashPassword(password string) (string, error) {
    b, err := bcrypt.GenerateFromPassword([]byte(password), bcryptCost)
    return string(b), err
}

func CheckPassword(hash, password string) error {
    return bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))
}

// internal/service/auth_service.go
func (s *AuthService) Register(ctx context.Context, email, password, name string) (*User, error) {
    if len(password) < 8 {
        return nil, ErrWeakPassword
    }
    hash, err := HashPassword(password)
    if err != nil {
        return nil, err
    }
    return s.userRepo.Create(ctx, &User{Email: email, Name: name, PasswordHash: hash})
}

// Handler — password asla loglanmaz
func (h *AuthHandler) Register(c fiber.Ctx) error {
    var req struct {
        Email    string `json:"email"`
        Password string `json:"password"`
        Name     string `json:"name"`
    }
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Register(c.Context(), req.Email, req.Password, req.Name)
    if errors.Is(err, service.ErrEmailTaken) {
        return fiber.NewError(fiber.StatusConflict, "email kullanımda")
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(sanitizeUser(user)))
}
```""",
    dene="""1. POST /v1/auth/register ile kullanıcı oluştur.
2. DB'de password_hash bcrypt formatında mı?
3. Aynı email → 409.""",
    hatalar=[
        ("Parolayı DB'ye plain kaydetmek", "bcrypt/argon2 hash"),
        ("Düşük bcrypt cost", "En az 10-12"),
        ("Password response'da", "Asla döndürme"),
        ("MD5/SHA1 ile parola hash", "bcrypt veya argon2 kullan"),
    ],
    quiz=[
        ("bcrypt neden yavaş?", "Brute-force maliyetini artırır"),
        ("Cost parametresi?", "Work factor; yüksek = daha güvenli"),
        ("argon2 avantajı?", "Memory-hard; GPU saldırısına direnç"),
    ],
    odev="""Register + email unique + password policy (min 8, 1 rakam). Integration test: başarılı kayıt ve duplicate email.""",
    next_link="05-02-giris-login-jwt-token-uretimi.md",
    next_title="Ders 4.5.2 — Login JWT",
)

L(
    file="05-02-giris-login-jwt-token-uretimi.md", num="4.5.2",
    title="Giriş (login) — JWT token üretimi", level="🔴", sure="40 dk", prereq="4.5.1",
    nedir="""**JWT** (JSON Web Token), imzalı token ile stateless kimlik doğrulama sağlar.

TaskFlow login:
1. Email + password doğrula
2. Access JWT üret (kısa ömür: 15dk)
3. `{ access_token, token_type: "Bearer", expires_in }` döndür""",
    neden="""Her istekte DB session lookup yavaş. JWT ile middleware sadece imzayı doğrular; microservice'e taşınabilir.""",
    nasil="""```go
import "github.com/golang-jwt/jwt/v5"

type Claims struct {
    UserID int64  `json:"user_id"`
    Role   string `json:"role"`
    jwt.RegisteredClaims
}

func (s *AuthService) Login(ctx context.Context, email, password string) (string, error) {
    user, err := s.userRepo.FindByEmail(ctx, email)
    if err != nil {
        return "", ErrInvalidCredentials
    }
    if err := CheckPassword(user.PasswordHash, password); err != nil {
        return "", ErrInvalidCredentials
    }
    claims := Claims{
        UserID: user.ID,
        Role:   user.Role,
        RegisteredClaims: jwt.RegisteredClaims{
            ExpiresAt: jwt.NewNumericDate(time.Now().Add(15 * time.Minute)),
            IssuedAt:  jwt.NewNumericDate(time.Now()),
            Issuer:    "taskflow",
        },
    }
    token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
    return token.SignedString([]byte(s.jwtSecret))
}

// Handler
func (h *AuthHandler) Login(c fiber.Ctx) error {
    // bind + validate
    token, err := h.svc.Login(c.Context(), req.Email, req.Password)
    if errors.Is(err, service.ErrInvalidCredentials) {
        return fiber.NewError(fiber.StatusUnauthorized, "geçersiz kimlik bilgileri")
    }
    return c.JSON(fiber.Map{
        "access_token": token,
        "token_type":   "Bearer",
        "expires_in":   900,
    })
}
```""",
    dene="""1. Register → Login → token al.
2. jwt.io'da payload decode et (secret verme!).
3. Yanlış parola → 401.""",
    hatalar=[
        ("JWT secret kısa/zayıf", "32+ karakter random"),
        ("Sensitive data JWT payload'da", "Minimal claims"),
        ("Algorithm none attack", "SigningMethodHS256 explicit"),
        ("Invalid credentials ayrımı", "Generic mesaj; user enumeration önle"),
    ],
    quiz=[
        ("Bearer token nasıl gönderilir?", "Authorization: Bearer <token>"),
        ("JWT imzası ne doğrular?", "Token değiştirilmediğini"),
        ("expires_in birimi?", "Saniye"),
    ],
    odev="""Login endpoint + JWT middleware iskeleti. Postman collection: register, login, protected route.""",
    next_link="05-03-token-yenileme-refresh-token.md",
    next_title="Ders 4.5.3 — Refresh token",
)

L(
    file="05-03-token-yenileme-refresh-token.md", num="4.5.3",
    title="Token yenileme (refresh token)", level="🔴", sure="35 dk", prereq="4.5.2",
    nedir="""**Access token** kısa ömürlü (15dk); **refresh token** uzun ömürlü (7 gün) ve sadece yeni access token almak için kullanılır.

Refresh token Redis veya DB'de hash'li saklanır; revoke edilebilir.""",
    neden="""Uzun access token çalındığında uzun süre geçerli kalır. Kısa access + refresh dengesi güvenlik ve UX sağlar.""",
    nasil="""```go
func (s *AuthService) Login(ctx context.Context, email, password string) (*TokenPair, error) {
    // ... doğrulama
    access, _ := s.signAccess(user)
    refresh := generateSecureToken(32)
    refreshHash := hashToken(refresh)

    _ = s.rdb.Set(ctx,
        fmt.Sprintf("taskflow:refresh:%s", refreshHash),
        fmt.Sprintf("%d", user.ID),
        7*24*time.Hour,
    ).Err()

    return &TokenPair{AccessToken: access, RefreshToken: refresh, ExpiresIn: 900}, nil
}

func (s *AuthService) Refresh(ctx context.Context, refreshToken string) (*TokenPair, error) {
    hash := hashToken(refreshToken)
    uid, err := s.rdb.Get(ctx, fmt.Sprintf("taskflow:refresh:%s", hash)).Result()
    if err == redis.Nil {
        return nil, ErrInvalidRefresh
    }
    user, _ := s.userRepo.GetByID(ctx, parseInt64(uid))
    access, _ := s.signAccess(user)
    return &TokenPair{AccessToken: access, ExpiresIn: 900}, nil
}

// POST /v1/auth/refresh { "refresh_token": "..." }
```""",
    dene="""1. Login → access + refresh al.
2. Access expire simüle (kısa TTL) veya bekle.
3. POST /refresh ile yeni access al.""",
    hatalar=[
        ("Refresh token'ı JWT payload'da sonsuz", "Ayrı token; revoke edilebilir sakla"),
        ("Refresh rotation yok", "Her refresh'te yeni refresh ver (opsiyonel)"),
        ("Refresh'i localStorage (XSS)", "HttpOnly cookie alternatif değerlendir"),
        ("Logout'ta refresh silmemek", "Redis'ten Del"),
    ],
    quiz=[
        ("Access vs refresh?", "Access API'ye; refresh yeni access için"),
        ("Refresh nerede saklanır?", "Redis/DB hash; client'ta opaque string"),
        ("Revoke nasıl?", "Redis key sil"),
    ],
    odev="""Refresh endpoint + logout (refresh invalidate). Token rotation implement et.""",
    next_link="05-04-middleware-ile-route-koruma.md",
    next_title="Ders 4.5.4 — Auth middleware",
)

L(
    file="05-04-middleware-ile-route-koruma.md", num="4.5.4",
    title="Middleware ile route koruma", level="🔴", sure="35 dk", prereq="4.5.3",
    nedir="""**Auth middleware**, `Authorization: Bearer` header'dan JWT parse eder, doğrular ve user bilgisini `c.Locals` ile handler'a taşır.

Korumalı route'lar bu middleware'den geçer.""",
    neden="""Her handler'da JWT parse tekrarı hatalı. Merkezi middleware tutarlı 401 ve claim extraction sağlar.""",
    nasil="""```go
// internal/middleware/auth.go
func JWTAuth(secret string) fiber.Handler {
    return func(c fiber.Ctx) error {
        auth := c.Get("Authorization")
        if !strings.HasPrefix(auth, "Bearer ") {
            return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")
        }
        tokenStr := strings.TrimPrefix(auth, "Bearer ")

        claims := &Claims{}
        token, err := jwt.ParseWithClaims(tokenStr, claims, func(t *jwt.Token) (interface{}, error) {
            if t.Method != jwt.SigningMethodHS256 {
                return nil, fmt.Errorf("unexpected method")
            }
            return []byte(secret), nil
        })
        if err != nil || !token.Valid {
            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz token")
        }

        c.Locals("user_id", claims.UserID)
        c.Locals("role", claims.Role)
        return c.Next()
    }
}

// router
v1 := app.Group("/v1")
auth := v1.Group("/auth")
auth.Post("/login", authH.Login)

protected := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))
protected.Get("/tasks", taskH.List)
protected.Post("/tasks", taskH.Create)
```""",
    dene="""1. Token olmadan GET /tasks → 401.
2. Geçerli token → 200.
3. Expired token → 401.""",
    hatalar=[
        ("Secret'ı middleware'de hardcode", "Config'ten geçir"),
        ("Locals key tutarsız", "user_id, role standart"),
        ("Public route'a middleware global", "Route group ile scope"),
        ("Clock skew ignore", "jwt.WithLeeway opsiyonel"),
    ],
    quiz=[
        ("Bearer prefix neden?", "HTTP Authorization scheme standardı"),
        ("c.Locals ne taşır?", "Request scope user_id, role"),
        ("Middleware sırası?", "Auth, rate limit, handler öncesi"),
    ],
    odev="""OptionalAuth middleware: token varsa parse et, yoksa devam. Public list + private detail senaryosu.""",
    next_link="05-05-rol-tabanli-erisim-rbac-admin-user.md",
    next_title="Ders 4.5.5 — RBAC",
)

L(
    file="05-05-rol-tabanli-erisim-rbac-admin-user.md", num="4.5.5",
    title="Rol tabanlı erişim (RBAC) — admin/user", level="🔴", sure="35 dk", prereq="4.5.4",
    nedir="""**RBAC**, kullanıcı **rolüne** göre erişim kontrolü. TaskFlow rolleri: `admin`, `user`.

Admin: tüm task/user yönetimi. User: kendi task'ları.""",
    neden="""Her authenticated user her şeye erişmemeli. Rol middleware ile endpoint bazlı yetki netleşir.""",
    nasil="""```go
// users.role kolonu: 'admin' | 'user'

func RequireRole(roles ...string) fiber.Handler {
    allowed := map[string]struct{}{}
    for _, r := range roles {
        allowed[r] = struct{}{}
    }
    return func(c fiber.Ctx) error {
        role, _ := c.Locals("role").(string)
        if _, ok := allowed[role]; !ok {
            return fiber.NewError(fiber.StatusForbidden, "yetki yok")
        }
        return c.Next()
    }
}

admin := v1.Group("", middleware.JWTAuth(cfg.JWTSecret), middleware.RequireRole("admin"))
admin.Get("/users", userH.List)
admin.Delete("/users/:id", userH.Delete)

user := v1.Group("", middleware.JWTAuth(cfg.JWTSecret))
user.Get("/tasks", taskH.ListMine)
user.Post("/tasks", taskH.Create)
```""",
    dene="""1. User token ile DELETE /users → 403.
2. Admin token → 200/204.
3. JWT claim'de role doğru mu kontrol et.""",
    hatalar=[
        ("Rol client'tan güvenmek", "JWT imzalı claim veya DB"),
        ("Tek mega-admin rolü", "İleride granular permission"),
        ("403 vs 401 karışıklığı", "Auth yok 401; rol yetersiz 403"),
        ("Default role belirsiz", "Register'da user varsayılan"),
    ],
    quiz=[
        ("401 vs 403?", "401 kimlik yok; 403 rol yetkisiz"),
        ("Rol nerede saklanır?", "users.role + JWT claim"),
        ("RequireRole nasıl çalışır?", "Locals role whitelist kontrol"),
    ],
    odev="""Seed admin kullanıcı; admin panel route'ları RBAC ile koru. Test: user vs admin matrix.""",
    next_link="05-06-kaynak-bazli-yetkilendirme.md",
    next_title="Ders 4.5.6 — Kaynak bazlı yetki",
)

L(
    file="05-06-kaynak-bazli-yetkilendirme.md", num="4.5.6",
    title="Kaynak bazlı yetkilendirme", level="🔴", sure="35 dk", prereq="4.5.5",
    nedir="""**Kaynak bazlı yetki:** Sadece rol değil, **kaynağın sahibi** kontrol edilir.

TaskFlow: user yalnızca `assignee_id = kendi id` veya `creator_id = kendi id` task'ı güncelleyebilir. Admin hepsini.""",
    neden="""RBAC alone yetmez: user A, user B'nin task'ını değiştirmemeli. Ownership service katmanında doğrulanır.""",
    nasil="""```go
func (s *TaskService) Update(ctx context.Context, actorID int64, role string, taskID int64, title string) (*Task, error) {
    task, err := s.repo.GetByID(ctx, taskID)
    if err != nil {
        return nil, err
    }
    if role != "admin" && task.AssigneeID != actorID && task.CreatorID != actorID {
        return nil, ErrForbidden
    }
    return s.repo.Update(ctx, taskID, title)
}

func (h *TaskHandler) Update(c fiber.Ctx) error {
    userID := c.Locals("user_id").(int64)
    role := c.Locals("role").(string)
    id, _ := c.ParamsInt("id")
    // bind req
    task, err := h.svc.Update(c.Context(), userID, role, int64(id), req.Title)
    if errors.Is(err, service.ErrForbidden) {
        return fiber.NewError(fiber.StatusForbidden, "bu göreve erişim yok")
    }
    return c.JSON(response.OK(task))
}
```""",
    dene="""1. User A task oluştur.
2. User B token ile A'nın task'ını PATCH → 403.
3. Admin token → 200.""",
    hatalar=[
        ("Yetkiyi sadece handler'da", "Service'te de doğrula (defense in depth)"),
        ("IDOR açığı", "Her kaynak erişiminde ownership check"),
        ("Admin bypass unutmak", "Role admin ise skip ownership"),
        ("assignee null edge case", "Creator veya public policy tanımla"),
    ],
    quiz=[
        ("IDOR ne?", "Insecure Direct Object Reference — başkasının kaynağına erişim"),
        ("Ownership nerede kontrol?", "Service katmanı (handler'a ek olarak)"),
        ("Admin bypass?", "role==admin ise ownership atla"),
    ],
    odev="""Task delete için ownership + admin policy. Property-based test: random user/task kombinasyonları.""",
    next_link="05-07-api-key-yonetimi.md",
    next_title="Ders 4.5.7 — API key",
)

L(
    file="05-07-api-key-yonetimi.md", num="4.5.7",
    title="API key yönetimi", level="🔴", sure="30 dk", prereq="4.5.6",
    nedir="""**API key**, makine-makine (M2M) entegrasyon için alternatif kimlik doğrulama. TaskFlow webhook veya CI entegrasyonu için `X-API-Key` header.

Key DB'de hash'li saklanır; plain key yalnızca oluşturulduğunda bir kez gösterilir.""",
    neden="""JWT kullanıcı oturumu içindir; uzun ömürlü servis hesabı için API key daha uygun. Revoke ve scope yönetilebilir.""",
    nasil="""```sql
CREATE TABLE api_keys (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id),
    key_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    scopes TEXT[] DEFAULT '{}',
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

```go
func APIKeyAuth(repo APIKeyRepository) fiber.Handler {
    return func(c fiber.Ctx) error {
        key := c.Get("X-API-Key")
        if key == "" {
            return c.Next() // veya 401 — policy
        }
        hash := sha256Hex(key)
        ak, err := repo.FindByHash(c.Context(), hash)
        if err != nil || (ak.ExpiresAt != nil && ak.ExpiresAt.Before(time.Now())) {
            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz api key")
        }
        c.Locals("user_id", ak.UserID)
        c.Locals("scopes", ak.Scopes)
        return c.Next()
    }
}
```""",
    dene="""1. Admin panelden API key oluştur.
2. X-API-Key ile protected endpoint çağır.
3. Key revoke sonrası 401.""",
    hatalar=[
        ("API key plain DB", "SHA-256 hash sakla"),
        ("Key'i loglamak", "Asla loglama"),
        ("Scope kontrolü yok", "scopes array ile endpoint eşle"),
        ("Rotation politikası yok", "Expires_at + yenileme"),
    ],
    quiz=[
        ("API key vs JWT?", "Key M2M uzun ömür; JWT kullanıcı oturumu"),
        ("Key hash neden?", "DB sızıntısında key kullanılamaz"),
        ("scopes ne?", "Key'in erişebildiği işlem kümesi"),
    ],
    odev="""API key CRUD (admin): oluştur, listele, revoke. Scope: tasks:read, tasks:write.""",
    next_link="05-08-oauth2-temelleri-opsiyonel.md",
    next_title="Ders 4.5.8 — OAuth2",
)

L(
    file="05-08-oauth2-temelleri-opsiyonel.md", num="4.5.8",
    title="OAuth2 temelleri (opsiyonel)", level="🔴", sure="40 dk", prereq="4.5.7",
    nedir="""**OAuth2**, kullanıcının parolasını üçüncü tarafa vermeden yetki devri sağlar. "Google ile giriş" TaskFlow'da OAuth2 authorization code flow ile yapılır.

Roller: Resource Owner (user), Client (TaskFlow), Authorization Server (Google), Resource Server (Google API).""",
    neden="""Kendi auth + sosyal login birlikte olabilir. OAuth2 standardı güvenli redirect ve token exchange tanımlar.""",
    nasil="""```go
// Redirect kullanıcıyı Google'a
app.Get("/v1/auth/google", func(c fiber.Ctx) error {
    url := oauthConfig.AuthCodeURL(state, oauth2.AccessTypeOffline)
    return c.Redirect().To(url)
})

// Callback
app.Get("/v1/auth/google/callback", func(c fiber.Ctx) error {
    if c.Query("state") != expectedState {
        return fiber.NewError(fiber.StatusBadRequest, "invalid state")
    }
    code := c.Query("code")
    token, err := oauthConfig.Exchange(c.Context(), code)
    if err != nil {
        return err
    }
    // token.AccessToken ile user info al; local user oluştur/bul
    user, _ := fetchGoogleProfile(token.AccessToken)
    jwt, _ := authSvc.IssueForUser(user)
    return c.JSON(fiber.Map{"access_token": jwt})
})
```

`golang.org/x/oauth2` paketi kullanılır.""",
    dene="""1. Google Cloud OAuth client oluştur.
2. Login redirect flow'u dene.
3. state parametresi CSRF korumasını doğrula.""",
    hatalar=[
        ("state parametresi yok", "CSRF koruması zorunlu"),
        ("Client secret frontend'de", "Secret sadece backend"),
        ("Redirect URI mismatch", "Google console'da exact URI"),
        ("OAuth token'ı JWT sanmak", "Exchange sonrası kendi JWT üret"),
    ],
    quiz=[
        ("Authorization code flow?", "Code al → backend exchange → token"),
        ("state neden?", "CSRF koruması"),
        ("TaskFlow neden kendi JWT üretir?", "Unified auth tüm client'lar için"),
    ],
    odev="""Google OAuth mock veya sandbox ile login. Local user link: google_sub kolonu.""",
    next_link="06-01-multipart-upload-c-bind-ile-dosya.md",
    next_title="Ders 4.6.1 — Multipart upload",
)

# ═══════════════════════════════════════════════════════════════════
# MODÜL 4.6 — File Upload / S3
# ═══════════════════════════════════════════════════════════════════

L(
    file="06-01-multipart-upload-c-bind-ile-dosya.md", num="4.6.1",
    title="Multipart upload — c.Bind() ile dosya", level="🟡", sure="30 dk", prereq="4.5.8",
    nedir="""**Multipart form**, dosya + metadata birlikte gönderilir. Fiber v3 `c.Bind().Form()` veya `c.FormFile()` ile dosya alınır.

TaskFlow: task'a ek dosya (attachment) yükleme.""",
    neden="""JSON ile binary dosya verimsiz (base64 şişer). Multipart standart upload yöntemidir.""",
    nasil="""```go
type UploadAttachmentRequest struct {
    TaskID int64               `form:"task_id"`
    File   *multipart.FileHeader `form:"file"`
}

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, err := c.FormFile("file")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    taskID, err := c.FormInt("task_id")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "task_id gerekli")
    }

    f, err := file.Open()
    if err != nil {
        return err
    }
    defer f.Close()

    path, err := h.svc.Save(c.Context(), taskID, file.Filename, f, file.Size)
    if err != nil {
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(fiber.Map{
        "path": path, "filename": file.Filename, "size": file.Size,
    }))
}
```

curl:
```bash
curl -X POST http://localhost:3000/v1/attachments \
  -H "Authorization: Bearer $TOKEN" \
  -F "task_id=1" \
  -F "file=@./rapor.pdf"
```""",
    dene="""1. curl -F ile PDF yükle.
2. Response'da path ve size gör.
3. file olmadan POST → 400.""",
    hatalar=[
        ("Dosyayı belleğe tamamen okumak", "Stream kullan; io.Copy"),
        ("Form field adı tutarsız", "API dokümantasyonunda belirt"),
        ("Open() defer Close unutmak", "defer f.Close()"),
        ("Auth middleware unutmak", "Upload korumalı route"),
    ],
    quiz=[
        ("multipart/form-data ne?", "Binary + field birlikte taşıyan encoding"),
        ("FormFile vs Bind?", "FormFile doğrudan; Bind struct mapping"),
        ("FileHeader.Size?", "Client bildirimi; güven için limit kontrol"),
    ],
    odev="""Attachment upload endpoint: metadata DB'ye, dosya geçici diske. List attachments by task_id.""",
    next_link="06-02-dosya-boyutu-limiti.md",
    next_title="Ders 4.6.2 — Dosya boyutu limiti",
)

L(
    file="06-02-dosya-boyutu-limiti.md", num="4.6.2",
    title="Dosya boyutu limiti", level="🟡", sure="20 dk", prereq="4.6.1",
    nedir="""Upload boyutu sınırlandırılmazsa disk/bellek tükenir. Fiber `BodyLimit` ve handler seviyesi kontrol.

TaskFlow: max 10 MB attachment.""",
    neden="""DoS: devasa dosya upload. Limit hem Fiber config hem handler'da enforce edilmeli.""",
    nasil="""```go
app := fiber.New(fiber.Config{
    BodyLimit: 10 * 1024 * 1024, // 10 MB global
})

const maxAttachmentSize = 10 * 1024 * 1024

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, err := c.FormFile("file")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    if file.Size > maxAttachmentSize {
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya 10MB'dan büyük")
    }
    // stream okurken de limit:
    lr := io.LimitReader(src, maxAttachmentSize+1)
    n, err := io.Copy(dst, lr)
    if n > maxAttachmentSize {
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya çok büyük")
    }
    // ...
}
```""",
    dene="""1. 1MB dosya → 201.
2. 15MB dosya → 413.
3. BodyLimit ve handler limit tutarlı mı?""",
    hatalar=[
        ("Sadece Content-Length güvenmek", "Stream okurken LimitReader"),
        ("Limit çok yüksek", "İş gereksinimine göre"),
        ("413 mesajı belirsiz", "Max boyutu mesajda söyle"),
        ("Global limit upload için düşük", "Route bazlı farklı limit zor"),
    ],
    quiz=[
        ("413 status?", "Request Entity Too Large"),
        ("BodyLimit ne?", "Fiber global request body sınırı"),
        ("LimitReader neden?", "Stream sırasında boyut aşımını yakala"),
    ],
    odev="""Config'ten MAX_UPLOAD_MB oku; limit middleware veya handler'da uygula.""",
    next_link="06-03-mime-type-dogrulama.md",
    next_title="Ders 4.6.3 — MIME doğrulama",
)

L(
    file="06-03-mime-type-dogrulama.md", num="4.6.3",
    title="MIME type doğrulama", level="🟡", sure="25 dk", prereq="4.6.2",
    nedir="""**MIME type**, dosya içeriğinin türünü belirtir. Sadece uzantıya güvenilmez — `malware.exe` → `malware.pdf` rename saldırısı.

TaskFlow: sadece `image/*`, `application/pdf` kabul.""",
    neden="""Kötü amaçlı dosya upload güvenlik açığı. Magic byte sniffing gerçek türü tespit eder.""",
    nasil="""```go
import "github.com/gabriel-vasile/mimetype"

var allowedMimes = map[string]struct{}{
    "image/jpeg": {},
    "image/png":  {},
    "application/pdf": {},
}

func validateFile(r io.Reader, filename string) ([]byte, string, error) {
    buf, err := io.ReadAll(io.LimitReader(r, 512)) // sniff için ilk bytes
    if err != nil {
        return nil, "", err
    }
    mime := mimetype.Detect(buf)
    if _, ok := allowedMimes[mime.String()]; !ok {
        return nil, "", fmt.Errorf("desteklenmeyen dosya türü: %s", mime.String())
    }
    return buf, mime.String(), nil
}

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, _ := c.FormFile("file")
    f, _ := file.Open()
    defer f.Close()
    buf, mime, err := validateFile(f, file.Filename)
    if err != nil {
        return fiber.NewError(fiber.StatusUnsupportedMediaType, err.Error())
    }
    // buf + kalan stream ile kaydet
}
```""",
    dene="""1. PDF upload → 201.
2. .pdf uzantılı text dosyası → 415.
3. PNG upload → 201.""",
    hatalar=[
        ("Sadece Header Content-Type", "Client yalan söyleyebilir"),
        ("Sadece uzantı kontrolü", "Magic byte sniff"),
        ("Tüm image/* wildcard", "Explicit whitelist"),
        ("Sniff sonrası stream kaybı", "buf'ı birleştir veya TeeReader"),
    ],
    quiz=[
        ("Magic byte ne?", "Dosya başındaki imza (PDF: %PDF)"),
        ("415 status?", "Unsupported Media Type"),
        ("mimetype.Detect ne yapar?", "İçerikten MIME tahmin eder"),
    ],
    odev="""Allowed mime list config'ten gelsin. Unit test: fake pdf, real pdf, exe-rename.""",
    next_link="06-04-guvenli-dosya-adi-path-traversal-korumasi.md",
    next_title="Ders 4.6.4 — Path traversal",
)

L(
    file="06-04-guvenli-dosya-adi-path-traversal-korumasi.md", num="4.6.4",
    title="Güvenli dosya adı (path traversal koruması)", level="🟡", sure="25 dk", prereq="4.6.3",
    nedir="""**Path traversal:** Saldırgan `../../../etc/passwd` gibi dosya adı ile sistem dosyasına yazmaya çalışır.

Güvenli ad: UUID + orijinal uzantı veya sanitize edilmiş basename.""",
    neden="""Kullanıcı controlled filename doğrudan path'e konursa arbitrary write açığı oluşur.""",
    nasil="""```go
import (
    "path/filepath"
    "github.com/google/uuid"
)

func safeFilename(original string) string {
    ext := filepath.Ext(original)
    ext = strings.ToLower(ext)
    allowedExt := map[string]struct{}{".pdf": {}, ".png": {}, ".jpg": {}, ".jpeg": {}}
    if _, ok := allowedExt[ext]; !ok {
        ext = ".bin"
    }
    return uuid.New().String() + ext
}

func (s *AttachmentService) Save(ctx context.Context, taskID int64, original string, r io.Reader) (string, error) {
    // Path traversal önleme
    clean := filepath.Base(original) // ../../../x → x
    if strings.Contains(clean, "..") {
        return "", errors.New("geçersiz dosya adı")
    }
    name := safeFilename(clean)
    dest := filepath.Join(s.uploadDir, fmt.Sprintf("task-%d", taskID), name)

    // dest uploadDir içinde mi?
    absDest, _ := filepath.Abs(dest)
    absRoot, _ := filepath.Abs(s.uploadDir)
    if !strings.HasPrefix(absDest, absRoot+string(os.PathSeparator)) {
        return "", errors.New("path traversal engellendi")
    }
    // os.MkdirAll + io.Copy
    return dest, nil
}
```""",
    dene="""1. Normal dosya adı → UUID.ext kayıt.
2. `../../etc/passwd` filename → hata.
3. Kaydedilen path uploadDir altında mı kontrol et.""",
    hatalar=[
        ("Kullanıcı filename'i path olarak kullanmak", "UUID + whitelist ext"),
        ("filepath.Join yeter sanmak", "Abs + prefix kontrol"),
        ("uploadDir relative belirsiz", "Absolute path config"),
        ("Orijinal adı DB'de saklamamak", "display_name ayrı kolon"),
    ],
    quiz=[
        ("Path traversal nedir?", "Dizin dışına çıkmak için .. kullanımı"),
        ("filepath.Base ne?", "Son path segmentini alır"),
        ("UUID filename faydası?", "Tahmin edilemez; çakışma yok"),
    ],
    odev="""Attachment tablosu: stored_name (uuid), original_name, mime, size. Download original_name ile Content-Disposition.""",
    next_link="06-05-s3-minio-ile-dosya-depolama.md",
    next_title="Ders 4.6.5 — S3/MinIO",
)

L(
    file="06-05-s3-minio-ile-dosya-depolama.md", num="4.6.5",
    title="S3/MinIO ile dosya depolama", level="🟡", sure="35 dk", prereq="4.6.4",
    nedir="""**S3** (AWS) ve **MinIO** (S3 uyumlu self-hosted) object storage'dır. TaskFlow production'da dosyaları disk yerine bucket'ta saklar.

```
s3://taskflow-attachments/task-42/uuid.pdf
```""",
    neden="""Local disk pod'lar arası paylaşılmaz; Kubernetes'te ephemeral. S3 ölçeklenebilir, yedekli, CDN entegrasyonu kolay.""",
    nasil="""docker-compose MinIO:
```yaml
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
```

Go AWS SDK v2:
```go
import "github.com/aws/aws-sdk-go-v2/service/s3"

func (s *S3Storage) Put(ctx context.Context, key string, r io.Reader, size int64, contentType string) error {
    _, err := s.client.PutObject(ctx, &s3.PutObjectInput{
        Bucket:        aws.String(s.bucket),
        Key:           aws.String(key),
        Body:          r,
        ContentLength: aws.Int64(size),
        ContentType:   aws.String(contentType),
    })
    return err
}

func (s *S3Storage) PresignedGet(ctx context.Context, key string, expiry time.Duration) (string, error) {
    ps := s3.NewPresignClient(s.client)
    req, err := ps.PresignGetObject(ctx, &s3.GetObjectInput{
        Bucket: aws.String(s.bucket),
        Key:    aws.String(key),
    }, s3.WithPresignExpires(expiry))
    return req.URL, err
}
```""",
    dene="""1. MinIO docker başlat; bucket oluştur.
2. Upload → S3 key dönsün.
3. Presigned URL ile tarayıcıdan indir.""",
    hatalar=[
        ("Bucket public ACL", "Private bucket + presigned URL"),
        ("Credential hardcode", "Env / IAM role"),
        ("Aynı key overwrite", "UUID key kullan"),
        ("Local dev'de S3 zorunlu", "Interface ile local/S3 swap"),
    ],
    quiz=[
        ("MinIO ne?", "S3 uyumlu self-hosted object storage"),
        ("Presigned URL?", "Geçici imzalı indirme linki"),
        ("PutObject key?", "Bucket içinde dosya yolu"),
    ],
    odev="""Storage interface: LocalStorage + S3Storage. Config STORAGE=local|s3 ile seç. MinIO integration test.""",
    next_link="06-06-sendfile-ile-dosya-sunumu.md",
    next_title="Ders 4.6.6 — SendFile",
)

L(
    file="06-06-sendfile-ile-dosya-sunumu.md", num="4.6.6",
    title="SendFile ile dosya sunumu", level="🟡", sure="25 dk", prereq="4.6.5",
    nedir="""**SendFile**, dosyayı HTTP yanıt gövdesi olarak verimli stream eder. Fiber `c.SendFile()` veya `c.Download()` kullanır.

TaskFlow: attachment indirme endpoint'i.""",
    neden="""Dosyayı belleğe okuyup JSON'a koymak büyük dosyada bellek patlatır. SendFile kernel seviyesinde zero-copy benzeri verimlilik sağlar.""",
    nasil="""```go
func (h *AttachmentHandler) Download(c fiber.Ctx) error {
    id, _ := c.ParamsInt("id")
    att, err := h.svc.GetByID(c.Context(), int64(id))
    if err != nil {
        return fiber.NewError(fiber.StatusNotFound, "ek bulunamadı")
    }
    // yetki kontrolü
    if err := h.svc.CanAccess(c.Context(), att, c.Locals("user_id").(int64)); err != nil {
        return fiber.NewError(fiber.StatusForbidden, "erişim yok")
    }

    if h.storage.IsLocal() {
        c.Set("Content-Disposition", fmt.Sprintf(`attachment; filename="%s"`, att.OriginalName))
        c.Set("Content-Type", att.MimeType)
        return c.SendFile(att.LocalPath)
    }
    // S3: redirect presigned URL
    url, err := h.storage.PresignedGet(c.Context(), att.S3Key, 15*time.Minute)
    if err != nil {
        return err
    }
    return c.Redirect().To(url)
}
```

Cache header (public static):
```go
c.Set("Cache-Control", "private, max-age=3600")
```""",
    dene="""1. Upload sonrası GET /attachments/:id/download.
2. Content-Disposition ile dosya adı doğru mu?
3. S3 modunda presigned redirect çalışıyor mu?""",
    hatalar=[
        ("Path traversal download'da", "DB'deki path/key güvenilir kaynak"),
        ("Auth bypass download", "Her indirmede yetki kontrol"),
        ("Content-Type yanlış", "DB'deki mime kullan"),
        ("Büyük dosyada belleğe okuma", "SendFile/stream kullan"),
    ],
    quiz=[
        ("SendFile vs io.ReadAll?", "SendFile stream; bellek verimli"),
        ("Content-Disposition attachment?", "Tarayıcı indirme tetikler"),
        ("S3'te neden redirect?", "Backend bandwidth tasarrufu"),
    ],
    odev="""Download endpoint tamamla: local + S3 modu, auth, mime, filename. E2E test: upload → download → hash karşılaştır.""",
    next_link=None,
    next_title=None,
)
