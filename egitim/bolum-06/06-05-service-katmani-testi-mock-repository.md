# Ders 6.5 — Service Katmanı Testi — Mock Repository

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 6.3–6.4

---

## 1. Bu Nedir?

**Service katmanı**, iş kurallarını barındırır: validation, transaction mantığı, domain hataları. Repository ise veri erişimini soyutlar.

```
Handler  →  Service  →  Repository  →  PostgreSQL
              ↑
         BU DERS: Service testi
         Repository mock'lanır
```

Mock repository, gerçek DB yerine **bellek içi sahte implementasyon** veya **test double** kullanır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

| Gerçek DB ile service testi | Mock repository ile |
|----------------------------|---------------------|
| Yavaş (100ms+) | Hızlı (<1ms) |
| Migration/schema bağımlı | Sadece interface sözleşmesi |
| Flaky (connection pool) | Deterministik |
| CI'da DB kurulumu gerekir | `go test` yeterli |

Service testi **iş kuralını** doğrular: "Email benzersiz olmalı", "Silinen kullanıcı login olamaz".

---

## 3. Nasıl Yapılır?

### Interface tanımı

```go
// internal/repository/user_repository.go
package repository

type UserRepository interface {
    FindByEmail(ctx context.Context, email string) (*domain.User, error)
    Create(ctx context.Context, u *domain.User) error
    Delete(ctx context.Context, id int64) error
}
```

### Service

```go
// internal/service/user_service.go
package service

type UserService struct {
    repo repository.UserRepository
}

func (s *UserService) Register(ctx context.Context, in domain.RegisterInput) (*domain.User, error) {
    if !strings.Contains(in.Email, "@") {
        return nil, domain.ErrInvalidEmail
    }

    existing, err := s.repo.FindByEmail(ctx, in.Email)
    if err != nil && !errors.Is(err, domain.ErrNotFound) {
        return nil, fmt.Errorf("repo find: %w", err)
    }
    if existing != nil {
        return nil, domain.ErrEmailTaken
    }

    user := &domain.User{Email: in.Email, Name: in.Name}
    if err := s.repo.Create(ctx, user); err != nil {
        return nil, fmt.Errorf("repo create: %w", err)
    }
    return user, nil
}
```

### Manuel mock repository

```go
// internal/service/user_service_test.go
type fakeUserRepo struct {
    users map[string]*domain.User
    err   error // kasıtlı hata enjekte
}

func newFakeUserRepo() *fakeUserRepo {
    return &fakeUserRepo{users: make(map[string]*domain.User)}
}

func (f *fakeUserRepo) FindByEmail(ctx context.Context, email string) (*domain.User, error) {
    if f.err != nil {
        return nil, f.err
    }
    u, ok := f.users[email]
    if !ok {
        return nil, domain.ErrNotFound
    }
    return u, nil
}

func (f *fakeUserRepo) Create(ctx context.Context, u *domain.User) error {
    if f.err != nil {
        return f.err
    }
    f.users[u.Email] = u
    u.ID = int64(len(f.users))
    return nil
}

func (f *fakeUserRepo) Delete(ctx context.Context, id int64) error {
    return nil
}
```

### Testler

```go
func TestUserService_Register_Success(t *testing.T) {
    repo := newFakeUserRepo()
    svc := service.NewUserService(repo)

    user, err := svc.Register(context.Background(), domain.RegisterInput{
        Email: "ali@test.com",
        Name:  "Ali",
    })
    if err != nil {
        t.Fatal(err)
    }
    if user.ID == 0 {
        t.Fatal("ID atanmalı")
    }
}

func TestUserService_Register_DuplicateEmail(t *testing.T) {
    repo := newFakeUserRepo()
    repo.users["ali@test.com"] = &domain.User{ID: 1, Email: "ali@test.com"}
    svc := service.NewUserService(repo)

    _, err := svc.Register(context.Background(), domain.RegisterInput{
        Email: "ali@test.com",
        Name:  "Veli",
    })
    if !errors.Is(err, domain.ErrEmailTaken) {
        t.Fatalf("beklenen ErrEmailTaken, gelen %v", err)
    }
}

func TestUserService_Register_RepoError(t *testing.T) {
    repo := newFakeUserRepo()
    repo.err = errors.New("db connection lost")
    svc := service.NewUserService(repo)

    _, err := svc.Register(context.Background(), domain.RegisterInput{
        Email: "yeni@test.com",
        Name:  "Yeni",
    })
    if err == nil {
        t.Fatal("repo hatası yukarı taşınmalı")
    }
}
```

### testify/mock alternatifi (opsiyonel)

```go
// go get github.com/stretchr/testify/mock
type MockUserRepo struct {
    mock.Mock
}

func (m *MockUserRepo) FindByEmail(ctx context.Context, email string) (*domain.User, error) {
    args := m.Called(ctx, email)
    if args.Get(0) == nil {
        return nil, args.Error(1)
    }
    return args.Get(0).(*domain.User), args.Error(1)
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Mevcut bir service için fake repository yazın.
2. Happy path + domain error + repo error senaryolarını test edin.
3. `errors.Is` ile sentinel error karşılaştırması yapın.
4. Sonuçları `notlarim/6.5.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Service'te SQL yazmak | Repository'ye taşı; service sadece iş kuralı |
| Mock'ta gerçek DB mantığı kopyalamak | Minimal fake; sadece test senaryosu |
| Context'i mock'ta ignore etmek | Deadline/cancel testleri için context kullan |
| Interface'i concrete type'a bağlamak | Constructor'da interface kabul et |
| Her testte aynı fake state | Her testte `newFakeUserRepo()` |

---

## 6. Mini Quiz

**S1:** Service testinde neden repository mock'lanır?  
**S2:** Sentinel error (`var ErrNotFound = errors.New(...)`) ne işe yarar?  
**S3:** Fake vs mock farkı nedir?  
**S4:** `errors.Is` neden `err == domain.ErrNotFound` yerine tercih edilir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Service'in iş kuralını DB bağımlılığından izole test etmek.  
**C2:** Karşılaştırılabilir, export edilebilir domain hataları tanımlar.  
**C3:** Fake çalışan basit implementasyon; mock çağrı beklentisi kaydeder (testify).  
**C4:** Wrapped error'larda (`fmt.Errorf("%w")`) `==` çalışmaz; `errors.Is` unwrap eder.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `OrderService` yaz: stok kontrolü, fiyat hesaplama, repo mock. En az 5 test: yetersiz stok, geçersiz ürün, repo timeout simülasyonu (`context.WithTimeout`).

---

## Sonraki Ders

→ [Ders 6.6 — Integration test — testcontainers + PostgreSQL](06-06-integration-test-testcontainers-postgresql.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
