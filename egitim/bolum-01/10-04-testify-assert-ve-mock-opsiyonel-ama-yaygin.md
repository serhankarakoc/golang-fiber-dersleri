# Ders 1.10.4 — testify — assert ve mock (opsiyonel ama yaygın)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**[testify](https://github.com/stretchr/testify)** üçüncü parti ama Go ekosisteminde en yaygın test yardımcı kütüphanesidir. Standart `testing` paketini **genişletir**; yerine geçmez.

Ana alt paketler:

| Paket | Rol |
|-------|-----|
| `assert` | Başarısızlıkta test devam eder |
| `require` | Başarısızlıkta test hemen durur (`Fatal` gibi) |
| `mock` | Arayüz implementasyonlarını sahteleyerek davranış doğrula |
| `suite` | Test suite yapısı (daha az kullanılır) |

```go
import (
    "testing"
    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/require"
)

func TestOrnek(t *testing.T) {
    require.Equal(t, 5, Topla(2, 3)) // fail → test durur
    assert.NotNil(t, obj)              // fail → sonraki satırlar çalışır
}
```

Analoji: Standart `testing` **çekiç**; testify **takım çantası** — aynı işi yaparsın ama vidalar daha hızlı sıkılır.

---

## 2. Neden Lazım?

- **Okunabilir assertion**: `assert.Equal(t, want, got)` mesajı otomatik üretir.
- **Zengin karşılaştırma**: `ElementsMatch`, `WithinDuration`, `ErrorIs`, `ErrorAs`.
- **Mock ile izolasyon**: Repository, HTTP client, clock gibi bağımlılıkları gerçek DB/API olmadan test edersin.
- **Ekip standardı**: Birçok açık kaynak Go projesi testify kullanır; okuma kolaylığı sağlar.

Go ekibi testify'i standart kütüphaneye dahil etmez; minimal bağımlılık isteyenler saf `testing` ile kalır. Ticari projelerde testify + mock kombinasyonu çok yaygındır.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/stretchr/testify@v1.10.0
```

### assert / require

```go
// service/user_test.go
package service

import (
    "errors"
    "testing"

    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/require"
)

func TestKullaniciAdiNormalize(t *testing.T) {
    tests := []struct {
        in, want string
    }{
        {"  Ali  ", "ali"},
        {"AYŞE", "ayşe"},
    }
    for _, tt := range tests {
        t.Run(tt.in, func(t *testing.T) {
            got := KullaniciAdiNormalize(tt.in)
            assert.Equal(t, tt.want, got)
        })
    }
}

func TestRepoHataZinciri(t *testing.T) {
    err := errors.New("db kapali")
    require.Error(t, err)
    assert.Contains(t, err.Error(), "kapali")
}
```

### mock — arayüz sahteleme

```go
// repo/repo.go
package repo

type Kullanici struct {
    ID   int
    Ad   string
    Email string
}

type KullaniciRepo interface {
    Bul(id int) (*Kullanici, error)
}
```

```go
// service/user.go
package service

import "myapp/repo"

type UserService struct {
    Repo repo.KullaniciRepo
}

func (s *UserService) EmailGetir(id int) (string, error) {
    u, err := s.Repo.Bul(id)
    if err != nil {
        return "", err
    }
    return u.Email, nil
}
```

```go
// service/user_test.go — mock
type mockRepo struct {
    mock.Mock
}

func (m *mockRepo) Bul(id int) (*repo.Kullanici, error) {
    args := m.Called(id)
    if u := args.Get(0); u != nil {
        return u.(*repo.Kullanici), args.Error(1)
    }
    return nil, args.Error(1)
}

func TestEmailGetir(t *testing.T) {
    m := new(mockRepo)
    m.On("Bul", 1).Return(&repo.Kullanici{ID: 1, Email: "a@b.co"}, nil)

    svc := &UserService{Repo: m}
    email, err := svc.EmailGetir(1)

    require.NoError(t, err)
    assert.Equal(t, "a@b.co", email)
    m.AssertExpectations(t)
}
```

### mock yerine elle fake (alternatif)

Küçük projelerde struct fake yeterli olabilir:

```go
type fakeRepo struct{ email string }

func (f *fakeRepo) Bul(id int) (*repo.Kullanici, error) {
    return &repo.Kullanici{Email: f.email}, nil
}
```

Mock, **çağrı sayısı ve argüman** doğrulaması gerektiğinde tercih edilir.
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. `go mod init egitim/ders-1-10-4` ile proje aç.
2. `repo` arayüzü + `service` katmanını yukarıdaki gibi kur.
3. testify `require` ile hata yolunu, `assert` ile başarı yolunu test et.
4. `mockRepo` ile `Bul` hiç çağrılmadan dönen senaryoyu da test et (`AssertNotCalled`).
5. testify olmadan aynı testi yaz; satır sayısı farkını not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Her yerde `assert` | İlk fail sonrası nil pointer panic | Ön koşullarda `require` |
| `AssertExpectations` unutmak | Beklenmeyen/extra çağrı kaçar | Test sonunda mutlaka çağır |
| Mock'ta `Get(0)` tip hatası | Panic | Dönüş tiplerini doğru cast et |
| testify'i zorunlu sanmak | Ek bağımlılık | Küçük paketlerde saf testing yeterli |
| Implementation mock'lama | Kırılgan test | Arayüz mock'la, concrete değil |

---

## 6. Mini Quiz

**S1:** `assert` ile `require` arasındaki fark nedir?  
**S2:** Mock ne zaman fake struct'tan iyidir?  
**S3:** testify standart kütüphane mi?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `require` fail olunca test durur; `assert` fail olsa da devam eder.  
**C2:** Çağrı sırası, argüman ve çağrı sayısı doğrulanacaksa.  
**C3:** Hayır; `go get` ile eklenen üçüncü parti pakettir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `UserService` için "kullanıcı bulunamadı" senaryosunu mock ile test et.
- Tablo güdümlü 3 case + testify kombinasyonu kullan.
- Mock kullanmadan fake repo ile aynı testleri yaz; hangisinin daha okunaklı olduğunu 5 cümleyle karşılaştır.
- Commit mesajı: `ders 1.10.4: testify assert ve mock ornegi`

---

## Sonraki Ders

→ [Ders 1.10.5 — go test -cover, -race, -bench](10-05-go-test-cover-race-bench.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
