# Ders 6.10 — Mock Desenleri — Interface Mock

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 6.5

---

## 1. Bu Nedir?

**Mock**, test sırasında bağımlılığın davranışını **programatik olarak tanımladığınız** sahte nesnedir. Go'da mock'lar **interface** üzerinden çalışır.

Mock türleri:

| Tür | Açıklama | Örnek |
|-----|----------|-------|
| Manuel fake | Basit in-memory impl | Ders 6.5 `fakeUserRepo` |
| Stub | Sabit yanıt döner | `return nil, ErrNotFound` |
| Spy | Çağrıları kaydeder | `calls []string` |
| Mock (strict) | Beklenti + doğrulama | testify/mock, gomock |

```
Production:  Service → PostgresUserRepo
Test:        Service → MockUserRepo (beklenti tanımlı)
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- External API (Stripe, SendGrid) testte çağrılmamalı
- Hata senaryolarını (timeout, 500) deterministik tetikleme
- "Bu method tam 1 kez çağrıldı mı?" doğrulaması
- Paralel testlerde izole davranış

Interface + mock, Go'nun **composition over inheritance** felsefesine uyar.

---

## 3. Nasıl Yapılır?

### testify/mock

```powershell
go get github.com/stretchr/testify/mock
```

```go
// internal/mocks/payment_gateway_mock.go
package mocks

import (
    "context"
    "github.com/stretchr/testify/mock"
)

type MockPaymentGateway struct {
    mock.Mock
}

func (m *MockPaymentGateway) Charge(ctx context.Context, amount int64, currency string) (string, error) {
    args := m.Called(ctx, amount, currency)
    return args.String(0), args.Error(1)
}
```

### Service testi — beklenti tanımlama

```go
func TestOrderService_Checkout_Success(t *testing.T) {
    payment := new(mocks.MockPaymentGateway)
    repo := newFakeOrderRepo()
    svc := service.NewOrderService(repo, payment)

    payment.On("Charge", mock.Anything, int64(9990), "TRY").
        Return("ch_abc123", nil)

    order, err := svc.Checkout(context.Background(), domain.CheckoutInput{
        UserID: 1,
        Amount: 9990,
    })
    if err != nil {
        t.Fatal(err)
    }
    if order.PaymentID != "ch_abc123" {
        t.Fatalf("payment id: %s", order.PaymentID)
    }

    payment.AssertExpectations(t) // Charge çağrıldı mı?
}

func TestOrderService_Checkout_PaymentFailed(t *testing.T) {
    payment := new(mocks.MockPaymentGateway)
    svc := service.NewOrderService(newFakeOrderRepo(), payment)

    payment.On("Charge", mock.Anything, mock.Anything, mock.Anything).
        Return("", errors.New("card declined"))

    _, err := svc.Checkout(context.Background(), domain.CheckoutInput{Amount: 100})
    if !errors.Is(err, domain.ErrPaymentFailed) {
        t.Fatalf("beklenen ErrPaymentFailed, gelen %v", err)
    }
}
```

### gomock (Uber) — kod üretimi

```powershell
go install go.uber.org/mock/mockgen@latest
mockgen -source=internal/repository/user_repository.go -destination=internal/mocks/user_repository_mock.go -package=mocks
```

```go
ctrl := gomock.NewController(t)
defer ctrl.Finish()

mockRepo := mocks.NewMockUserRepository(ctrl)
mockRepo.EXPECT().
    FindByEmail(gomock.Any(), "test@x.com").
    Return(nil, domain.ErrNotFound)
```

### Manuel spy pattern

```go
type spyEmailSender struct {
    sent []string
}

func (s *spyEmailSender) Send(ctx context.Context, to, subject, body string) error {
    s.sent = append(s.sent, to)
    return nil
}

func TestWelcomeEmailSent(t *testing.T) {
    sender := &spyEmailSender{}
    svc := service.NewAuthService(repo, sender)
    svc.Register(ctx, input)
    if len(sender.sent) != 1 || sender.sent[0] != input.Email {
        t.Fatal("welcome email gönderilmedi")
    }
}
```

### Mock vs gerçek — ne zaman?

| Durum | Seçim |
|-------|-------|
| İş kuralı testi | Mock |
| SQL doğruluğu | testcontainers (Ders 6.6) |
| HTTP client dış API | Mock veya httptest server |
| Fiber handler | Service mock |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Mevcut bir external dependency için testify mock yazın.
2. Success + failure + "method hiç çağrılmamalı" senaryolarını test edin.
3. `AssertExpectations(t)` ile unutulan çağrıları yakalayın.
4. Notları `notlarim/6.10.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Concrete type'a mock | Interface tanımla, production'da inject et |
| `mock.Anything` aşırı kullanımı | Kritik parametreleri exact match yap |
| Mock'u production'a import | `internal/mocks/` sadece `_test.go` veya test paketi |
| Her testte mock state paylaşımı | Her testte `new(Mock...)` |
| Over-mocking | Sadece sınır dışı bağımlılıkları mock'la |

---

## 6. Mini Quiz

**S1:** Go'da mock neden interface gerektirir?  
**S2:** Fake ile mock (testify) farkı nedir?  
**S3:** `AssertExpectations(t)` ne yapar?  
**S4:** mockgen ne üretir?

**S5:** Route constraint ne zaman devreye girer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go'da struct embedding olmadan runtime polymorphism interface ile sağlanır.  
**C2:** Fake basit impl; mock çağrı beklentisi kaydeder ve doğrular.  
**C3:** `On()` ile tanımlanan tüm beklentilerin karşılandığını kontrol eder.  
**C4:** Interface'den mock struct ve EXPECT metodları üreten Go kodu.

**C5:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.

</details>

---

## 7. Ödev

**Görev:** `NotificationService` için 3 mock bağımlılık: EmailSender, SMSSender, PushSender. Checkout sonrası hepsinin çağrıldığını spy/mock ile doğrula. Payment fail'de hiçbiri çağrılmamalı.

---

## Sonraki Ders

→ [Ders 6.11 — Fuzzing (`go test -fuzz`)](06-11-fuzzing-go-test-fuzz.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
