# Ders 4.3.5 — Repository pattern — SQL sorguları

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.3.4

---

## 1. Bu Nedir?

**Repository**, veri erişim kodunu tek pakette toplar. Service SQL bilmez; arayüz üzerinden konuşur.

TaskFlow: `TaskRepository` interface + `PostgresTaskRepo` implementasyonu.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

SQL dağılırsa değişiklik zorlaşır. Testte mock repo kullanılır. Yarın read replica veya farklı DB'ye geçiş service'i etkilemez.

---

## 3. Nasıl Yapılır?

```go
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
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-5 -Force
cd alistirmalar/ders-4-3-5
go mod init ders-4-3-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SQL sorguları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Repository'de HTTP status | Sadece domain error döndür |
| SELECT * Scan | Explicit kolon listesi |
| ErrNoRows'u ignore | ErrNotFound'a çevir |
| Context skip | Tüm metotlara ctx geçir |

---

## 6. Mini Quiz

**S1:** Repository neden interface?

**S2:** pgx.ErrNoRows ne?

**S3:** SQL nerede yaşar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Mock ve alternatif implementasyon
**C2:** Sorgu sonuç dönmedi
**C3:** Yalnızca repository implementasyonunda

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

UserRepository yaz: FindByEmail, Insert. Duplicate email için özel error tipi tanımla.

---

## Sonraki Ders

→ [Ders 4.3.6 — Transaction](03-06-transaction-begin-commit-rollback.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
