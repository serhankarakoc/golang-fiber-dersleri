# Ders 8.18 — Unit + Integration Test Suite

🏆 **Seviye:** Uzman  
**Süre:** ~75 dakika  
**Ön koşul:** Ders 8.9

---

## 1. Bu Nedir?

| Test tipi | Ne test eder? | Hız | Bağımlılık |
|-----------|---------------|-----|------------|
| **Unit** | Tek fonksiyon/paket | ms | Mock |
| **Integration** | HTTP + DB birlikte | saniye | Gerçek/test DB |
| **E2E** | Tam sistem | dakika | Docker compose |

TaskFlow hedefi: **%70+ coverage**, kritik path'ler integration test.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Refactoring güveni
- CI'da otomatik regresyon
- Mülakat: "Test yazıyor musun?" → evet, kanıtı var
- Durum makinesi gibi iş kuralları unit test ile hızlı doğrulanır

---

## 3. Nasıl Yapılır?

### Unit test — durum makinesi

```go
// internal/domain/task_test.go
func TestTaskStatus_CanTransitionTo(t *testing.T) {
    tests := []struct {
        from, to domain.TaskStatus
        want     bool
    }{
        {domain.StatusTodo, domain.StatusDoing, true},
        {domain.StatusTodo, domain.StatusDone, false},
        {domain.StatusDoing, domain.StatusDone, true},
        {domain.StatusDone, domain.StatusTodo, false},
    }
    for _, tt := range tests {
        if got := tt.from.CanTransitionTo(tt.to); got != tt.want {
            t.Errorf("%s → %s = %v, want %v", tt.from, tt.to, got, tt.want)
        }
    }
}
```

### Mock repository

```go
// internal/service/task_service_test.go
type mockTaskRepo struct {
    tasks map[uuid.UUID]*domain.Task
}

func (m *mockTaskRepo) FindByID(ctx context.Context, id uuid.UUID) (*domain.Task, error) {
    t, ok := m.tasks[id]
    if !ok {
        return nil, domain.ErrNotFound
    }
    return t, nil
}

func TestTaskService_Transition_Invalid(t *testing.T) {
    taskID := uuid.New()
    repo := &mockTaskRepo{tasks: map[uuid.UUID]*domain.Task{
        taskID: {ID: taskID, Status: domain.StatusTodo},
    }}
    svc := service.NewTaskService(repo, nil)

    _, err := svc.Transition(context.Background(), uuid.New(), taskID, "complete")
    if !errors.Is(err, domain.ErrInvalidTransition) {
        t.Fatalf("beklenen ErrInvalidTransition, got %v", err)
    }
}
```

### Integration test — testcontainers

```go
// test/integration/setup_test.go
func TestMain(m *testing.M) {
    ctx := context.Background()
    container, err := postgres.Run(ctx, "postgres:16-alpine",
        postgres.WithDatabase("taskflow_test"),
        postgres.WithUsername("test"),
        postgres.WithPassword("test"),
    )
    if err != nil {
        log.Fatal(err)
    }
    connStr, _ := container.ConnectionString(ctx, "sslmode=disable")
    database.RunMigrations(connStr)
    testDB = connStr
    code := m.Run()
    container.Terminate(ctx)
    os.Exit(code)
}
```

### HTTP integration test

```go
func TestAuthFlow_RegisterLoginMe(t *testing.T) {
    app := setupTestApp(t) // fiber app + test DB

    // Register
    resp := httptest.NewRequest("POST", "/api/v1/auth/register", strings.NewReader(
        `{"email":"test@x.com","password":"password123","name":"Test"}`,
    ))
    resp.Header.Set("Content-Type", "application/json")
    result, _ := app.Test(resp)
    if result.StatusCode != 201 {
        t.Fatalf("register: %d", result.StatusCode)
    }

    // Login
    resp = httptest.NewRequest("POST", "/api/v1/auth/login", strings.NewReader(
        `{"email":"test@x.com","password":"password123"}`,
    ))
    resp.Header.Set("Content-Type", "application/json")
    result, _ = app.Test(resp)
    body, _ := io.ReadAll(result.Body)
    var tokens domain.TokenPair
    json.Unmarshal(body, &tokens)

    // Me
    req := httptest.NewRequest("GET", "/api/v1/me", nil)
    req.Header.Set("Authorization", "Bearer "+tokens.AccessToken)
    result, _ = app.Test(req)
    if result.StatusCode != 200 {
        t.Fatalf("me: %d", result.StatusCode)
    }
}
```

### Makefile

```makefile
test:
	go test ./... -count=1 -race

test-cover:
	go test ./... -coverprofile=coverage.out
	go tool cover -html=coverage.out -o coverage.html

test-integration:
	go test ./test/integration/... -tags=integration -count=1 -timeout=5m
```

### testify (opsiyonel)

```go
import "github.com/stretchr/testify/assert"
assert.Equal(t, 201, result.StatusCode)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `go test ./internal/domain/...` — unit testler geçsin.
2. `make test-cover` — coverage raporu aç.
3. Integration test ile tam auth flow.
4. `-race` flag ile race condition tara.
5. Bilerek kırık test yaz → CI simülasyonu.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sadece happy path | 401, 403, 422 senaryoları |
| Test DB = prod DB | Ayrı test DB / testcontainers |
| Testler arası veri kalıntısı | Her test öncesi truncate veya transaction rollback |
| `t.Parallel()` + paylaşılan DB | Dikkatli kullan veya izole et |
| Mock'ta gerçek DB çağrısı | Interface ile tam mock |

---

## 6. Mini Quiz

**S1:** Unit vs integration farkı?

**S2:** `-race` flag ne yapar?

**S3:** testcontainers neden tercih edilir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Unit izole/mock; integration gerçek bileşenlerle birlikte.

**C2:** Go race detector'ı çalıştırır; data race bulur.

**C3:** Her geliştiricide aynı PostgreSQL versiyonu; kurulum gerektirmez.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Domain unit testleri + auth integration test + coverage ≥ %70 core paketlerde.

Commit: `test: unit and integration test suite (ders 8.18)`

---

## Sonraki Ders

→ [Ders 8.19 — GitHub Actions CI](08-19-github-actions-ci.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
