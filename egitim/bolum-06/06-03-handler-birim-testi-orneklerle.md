# Ders 6.3 — Handler Birim Testi — Örneklerle

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 6.1–6.2

---

## 1. Bu Nedir?

**Handler birim testi**, HTTP katmanının giriş/çıkış davranışını — status code, header, JSON gövdesi — gerçek veritabanı veya ağ olmadan doğrular.

Test piramidi:

```
        / E2E \          ← az, yavaş
       / Integr. \       ← orta
      /  Handler   \     ← çok, hızlı  ← BU DERS
     /   Service    \
    /  Repository    \
```

Handler testinde **service mock'lanır**; handler'ın HTTP sözleşmesine odaklanılır.

---

## 2. Neden Lazım?

Handler, API'nin dış dünyaya bakan yüzüdür. Yanlış status code veya eksik validation:

- Mobil uygulama crash
- Frontend hatalı state
- OpenAPI sözleşmesi ihlali

Service katmanı ayrı test edilir (Ders 6.5); handler testi ince ve hızlı kalır.

---

## 3. Nasıl Yapılır?

### Üretim kodu

```go
// internal/handler/user_handler.go
package handler

type UserService interface {
    GetByID(ctx context.Context, id int64) (*domain.User, error)
    Create(ctx context.Context, u domain.CreateUserInput) (*domain.User, error)
}

type UserHandler struct {
    svc UserService
}

func NewUserHandler(svc UserService) *UserHandler {
    return &UserHandler{svc: svc}
}

func (h *UserHandler) GetByID(c fiber.Ctx) error {
    id, err := c.ParamsInt("id")
    if err != nil || id <= 0 {
        return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{
            "error": "geçersiz id",
        })
    }

    user, err := h.svc.GetByID(c.Context(), int64(id))
    if errors.Is(err, domain.ErrNotFound) {
        return c.Status(fiber.StatusNotFound).JSON(fiber.Map{"error": "bulunamadı"})
    }
    if err != nil {
        return c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{"error": "sunucu hatası"})
    }

    return c.JSON(user)
}
```

### Mock service

```go
// internal/handler/user_handler_test.go
type mockUserService struct {
    getByID func(ctx context.Context, id int64) (*domain.User, error)
}

func (m *mockUserService) GetByID(ctx context.Context, id int64) (*domain.User, error) {
    return m.getByID(ctx, id)
}

func (m *mockUserService) Create(ctx context.Context, in domain.CreateUserInput) (*domain.User, error) {
    return nil, nil
}
```

### Test tablosu (table-driven)

```go
func TestUserHandler_GetByID(t *testing.T) {
    tests := []struct {
        name       string
        path       string
        mockFn     func(ctx context.Context, id int64) (*domain.User, error)
        wantStatus int
        wantBody   string
    }{
        {
            name: "başarılı",
            path: "/users/1",
            mockFn: func(ctx context.Context, id int64) (*domain.User, error) {
                return &domain.User{ID: 1, Name: "Ali"}, nil
            },
            wantStatus: 200,
            wantBody:   `"name":"Ali"`,
        },
        {
            name:       "geçersiz id",
            path:       "/users/abc",
            mockFn:     nil,
            wantStatus: 400,
            wantBody:   `"geçersiz id"`,
        },
        {
            name: "bulunamadı",
            path: "/users/99",
            mockFn: func(ctx context.Context, id int64) (*domain.User, error) {
                return nil, domain.ErrNotFound
            },
            wantStatus: 404,
            wantBody:   `"bulunamadı"`,
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            svc := &mockUserService{getByID: tt.mockFn}
            h := handler.NewUserHandler(svc)

            app := fiber.New()
            app.Get("/users/:id", h.GetByID)

            resp, err := app.Test(httptest.NewRequest("GET", tt.path, nil))
            if err != nil {
                t.Fatal(err)
            }
            defer resp.Body.Close()

            if resp.StatusCode != tt.wantStatus {
                t.Fatalf("status: got %d want %d", resp.StatusCode, tt.wantStatus)
            }

            body, _ := io.ReadAll(resp.Body)
            if !strings.Contains(string(body), tt.wantBody) {
                t.Fatalf("body %q içermiyor: %s", tt.wantBody, body)
            }
        })
    }
}
```

### POST validation testi

```go
func TestUserHandler_Create_Validation(t *testing.T) {
    app := setupAppWithMock(nil)

    req := httptest.NewRequest("POST", "/users", strings.NewReader(`{"email":""}`))
    req.Header.Set("Content-Type", "application/json")

    resp, _ := app.Test(req)
    defer resp.Body.Close()

    if resp.StatusCode != fiber.StatusBadRequest {
        t.Fatalf("boş email 400 dönmeli, gelen %d", resp.StatusCode)
    }
}
```

---

## 4. Dene

1. Mevcut projenizde bir handler için table-driven test yazın.
2. En az 4 senaryo: happy path, validation, not found, internal error.
3. `t.Run` ile alt testleri `-run TestUserHandler_GetByID/başarılı` şeklinde filtreleyin.
4. Sonuçları `notlarim/6.3.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Gerçek DB ile handler testi | Service'i mock'la |
| Sadece status code kontrolü | JSON gövde ve header da assert et |
| Her testte router'ı sıfırdan kurmamak | `setupApp(t)` helper kullan |
| `Content-Type` header unutmak | POST/PUT testlerinde set et |
| Hata mesajını tam string eşleştirmek | Kırılgan; anahtar alanları kontrol et |

---

## 6. Mini Quiz

**S1:** Handler testinde service neden mock'lanır?  
**S2:** Table-driven testin avantajı nedir?  
**S3:** `t.Run` ne sağlar?  
**S4:** 404 ile 400 arasındaki fark handler testinde neden önemli?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Handler'ın HTTP sözleşmesini izole test etmek; DB/network bağımlılığını kaldırmak.  
**C2:** Yeni senaryo eklemek kolay; okunabilirlik artar; tek fonksiyonda çok case.  
**C3:** Alt testler; paralel çalıştırma, filtreleme ve bağımsız fail raporu.  
**C4:** REST semantiği; istemci farklı aksiyon alır (retry vs kullanıcıya hata göster).

</details>

---

## 7. Ödev

**Görev:** `ProductHandler` için CRUD handler testleri yaz (GET list, GET one, POST, DELETE). Her endpoint en az 2 senaryo. Mock service ile `go test -cover` çıktısında handler paketi %70+ olsun.

---

## Sonraki Ders

→ [Ders 6.4 — Middleware birim testi](06-04-middleware-birim-testi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
