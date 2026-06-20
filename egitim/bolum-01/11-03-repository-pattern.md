# Ders 1.11.3 — Repository pattern

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Repository pattern**, veri erişim mantığını **arayüz arkasına** gizler. Servis katmanı SQL/NoSQL detayını bilmez; `KullaniciRepo` arayüzü ile konuşur.

```go
type KullaniciRepo interface {
    Bul(ctx context.Context, id int) (*Kullanici, error)
    Kaydet(ctx context.Context, k *Kullanici) error
    Sil(ctx context.Context, id int) error
}
```

Implementasyonlar: `PostgresKullaniciRepo`, `MemoryKullaniciRepo` (test), belki `CachedKullaniciRepo` (decorator).

Analoji: **Kütüphane görevlisi** — sen "123 numaralı kitap" dersin; görevli raftan bulur (PostgreSQL), sen rafları bilmezsin.

---

## 2. Neden Lazım?

- **Test edilebilirlik**: Gerçek DB olmadan memory repo ile servis testi.
- **Depo değişimi**: PostgreSQL → SQLite geçişi servisi etkilemez.
- **Tek sorumluluk**: Handler HTTP, service iş kuralı, repo persistence.
- **context.Context**: İptal ve timeout her katmanda taşınır.

Fiber handler → service → repository katmanlı mimari production standardıdır.

---

## 3. Nasıl Yapılır?

### Domain model

```go
// domain/user.go
package domain

type Kullanici struct {
    ID    int
    Ad    string
    Email string
}
```

### Repository arayüzü

```go
// repo/user_repo.go
package repo

import (
    "context"
    "errors"
    "myapp/domain"
)

var ErrBulunamadi = errors.New("kullanici bulunamadi")

type KullaniciRepo interface {
    Bul(ctx context.Context, id int) (*domain.Kullanici, error)
    EmailIleBul(ctx context.Context, email string) (*domain.Kullanici, error)
    Kaydet(ctx context.Context, k *domain.Kullanici) error
}
```

### Memory implementasyon (test/dev)

```go
// repo/memory_user.go
package repo

import (
    "context"
    "sync"
    "myapp/domain"
)

type MemoryKullaniciRepo struct {
    mu   sync.RWMutex
    data map[int]domain.Kullanici
    seq  int
}

func NewMemoryKullaniciRepo() *MemoryKullaniciRepo {
    return &MemoryKullaniciRepo{data: make(map[int]domain.Kullanici)}
}

func (r *MemoryKullaniciRepo) Bul(ctx context.Context, id int) (*domain.Kullanici, error) {
    if err := ctx.Err(); err != nil {
        return nil, err
    }
    r.mu.RLock()
    defer r.mu.RUnlock()
    k, ok := r.data[id]
    if !ok {
        return nil, ErrBulunamadi
    }
    return &k, nil
}

func (r *MemoryKullaniciRepo) Kaydet(ctx context.Context, k *domain.Kullanici) error {
    if err := ctx.Err(); err != nil {
        return err
    }
    r.mu.Lock()
    defer r.mu.Unlock()
    if k.ID == 0 {
        r.seq++
        k.ID = r.seq
    }
    r.data[k.ID] = *k
    return nil
}

func (r *MemoryKullaniciRepo) EmailIleBul(ctx context.Context, email string) (*domain.Kullanici, error) {
    // ... map uzerinde arama
    return nil, ErrBulunamadi
}
```

### Service katmanı

```go
// service/user_service.go
package service

import (
    "context"
    "fmt"
    "myapp/domain"
    "myapp/repo"
)

type UserService struct {
    Repo repo.KullaniciRepo
}

func (s *UserService) ProfilGetir(ctx context.Context, id int) (*domain.Kullanici, error) {
    k, err := s.Repo.Bul(ctx, id)
    if err != nil {
        return nil, fmt.Errorf("profil getir: %w", err)
    }
    return k, nil
}
```

### Postgres iskelet (database/sql)

```go
type PostgresKullaniciRepo struct {
    db *sql.DB
}

func (r *PostgresKullaniciRepo) Bul(ctx context.Context, id int) (*domain.Kullanici, error) {
    row := r.db.QueryRowContext(ctx,
        `SELECT id, ad, email FROM kullanicilar WHERE id = $1`, id)
    var k domain.Kullanici
    if err := row.Scan(&k.ID, &k.Ad, &k.Email); err != nil {
        if errors.Is(err, sql.ErrNoRows) {
            return nil, repo.ErrBulunamadi
        }
        return nil, err
    }
    return &k, nil
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `domain`, `repo`, `service` paketlerini ayır.
2. `MemoryKullaniciRepo` ile kaydet + bul akışını test et.
3. `UserService.ProfilGetir` için mock veya memory repo testi yaz.
4. `context.WithTimeout` ile iptal edilen `Bul` çağrısını simüle et.
5. `ErrBulunamadi` için `errors.Is` kullanan test ekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Repo'da iş kuralı | Katman karışır | Validasyon service'te |
| Dev SQL'i handler'da | Test edilemez | Repo arayüzü |
| ctx parametresini atlama | Timeout çalışmaz | Her repo metodunda ctx |
| Generic `Repository[T]` abartısı | Go'da basit tut | Domain bazlı arayüz |
| ErrNoRows'u dışarı sızdırmak | Leaky abstraction | `ErrBulunamadi` map et |

---

## 6. Mini Quiz

**S1:** Repository pattern'in amacı nedir?  
**S2:** Test için hangi implementasyon idealdir?  
**S3:** `sql.ErrNoRows` servise nasıl yansımalı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Veri erişimini arayüzle soyutlamak; üst katmanları depodan ayırmak.  
**C2:** `MemoryKullaniciRepo` veya mock.  
**C3:** Repo içinde `ErrBulunamadi` gibi domain hatasına çevrilmeli.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- `UrunRepo` arayüzü + memory + service katmanı ekle.
- Fiber handler'dan (iskelet yeterli) service'e bağla — HTTP sadece JSON dönsün.
- Repository ve active record (model içinde Save) farkını 4 cümleyle karşılaştır.
- Commit mesajı: `ders 1.11.3: repository pattern kullanici`

---

## Sonraki Ders

→ [Ders 1.11.4 — Factory pattern](11-04-factory-pattern.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
