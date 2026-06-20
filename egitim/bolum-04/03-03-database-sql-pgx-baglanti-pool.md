# Ders 4.3.3 — database/sql + pgx — bağlantı, pool

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.3.2

---

## 1. Bu Nedir?

**pgx**, PostgreSQL için yüksek performanslı Go driver'ıdır. `pgxpool` bağlantı havuzu yönetir — her istekte yeni TCP bağlantısı açmaz.

TaskFlow `github.com/jackc/pgx/v5/pgxpool` kullanır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Her HTTP isteğinde yeni DB bağlantısı açmak yavaş ve kaynak tüketir. Pool hazır bağlantıları yeniden kullanır.

---

## 3. Nasıl Yapılır?

```go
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
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-3 -Force
cd alistirmalar/ders-4-3-3
go mod init ders-4-3-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **bağlantı, pool** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| pool.Close unutmak | defer pool.Close() main'de |
| Context kullanmamak | QueryRow(ctx, ...) timeout için |
| Her sorguda pool.New | Tek pool uygulama boyunca |
| Scan tip uyumsuzluğu | Kolon tipleri Go değişkenleriyle eşleşmeli |

---

## 6. Mini Quiz

**S1:** Pool ne sağlar?

**S2:** $1 placeholder neden?

**S3:** Ping ne zaman?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Bağlantı yeniden kullanımı ve sınır
**C2:** SQL injection önleme
**C3:** Başlangıçta bağlantı doğrulama

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Health endpoint'e DB ping ekle: SELECT 1 başarısızsa 503 dönsün.

---

## Sonraki Ders

→ [Ders 4.3.4 — Migration](03-04-migration-golang-migrate-veya-goose.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
