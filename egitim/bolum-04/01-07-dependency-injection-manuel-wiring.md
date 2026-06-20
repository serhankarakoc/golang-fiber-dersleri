# Ders 4.1.7 — Dependency injection — manuel wiring

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.1.6

---

## 1. Bu Nedir?

**Dependency Injection (DI)**, bir bileşenin ihtiyaç duyduğu bağımlılıkların **dışarıdan verilmesi**dir.

TaskFlow'da `TaskService`, `TaskRepository` arayüzünü constructor'da alır — somut PostgreSQL repo'sunu kendisi oluşturmaz.

**Benzetme:** Şef mutfağa malzemeyi kendisi yetiştirmez; tedarikçiden (main.go) alır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Service doğrudan `pgxpool` oluşturursa unit testte gerçek DB gerekir. Arayüz + constructor injection ile mock repository enjekte edilir. `main.go` tüm grafiği bir araya getirir (composition root).

---

## 3. Nasıl Yapılır?

```go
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
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-1-7 -Force
cd alistirmalar/ders-4-1-7
go mod init ders-4-1-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **manuel wiring** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Service içinde pool.New çağırmak | Repository main'de oluşturulup enjekte edilsin |
| Global değişkenle singleton | Constructor injection tercih et |
| Arayüz yerine somut tip | Test için arayüz kullan |
| Handler'a doğrudan repo vermek | Handler → Service → Repository zinciri |

---

## 6. Mini Quiz

**S1:** Composition root nedir?

**S2:** DI neden test kolaylaştırır?

**S3:** Manuel DI yeterli mi?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tüm bağımlılıkların birleştirildiği yer — genelde main.go
**C2:** Mock bağımlılık enjekte edilebilir
**C3:** Küçük-orta projelerde evet; Wire/fx opsiyonel

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

UserService için mock repository ile 3 unit test yaz: Create başarılı, boş email, duplicate email.

---

## Sonraki Ders

→ [Ders 4.1.8 — google/wire](01-08-google-wire-veya-uber-fx-opsiyonel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
