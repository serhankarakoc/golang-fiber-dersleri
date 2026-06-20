# Ders 2.8.2 — Redis, PostgreSQL, MySQL, MongoDB, SQLite

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.8.1

---

## 1. Bu Nedir?

Fiber ekibi, `fiber.Storage` arayüzünü implemente eden resmi sürücü paketleri yayımlar. Bu dersteki beş sürücü en sık kullanılan kalıcı depolama seçenekleridir:

| Sürücü | Paket | Tipik kullanım |
|--------|-------|----------------|
| Redis | `github.com/gofiber/storage/redis/v3` | Oturum, rate limit, cache |
| PostgreSQL | `github.com/gofiber/storage/postgres/v3` | Kalıcı oturum, audit log |
| MySQL | `github.com/gofiber/storage/mysql/v3` | Aynı PostgreSQL senaryoları |
| MongoDB | `github.com/gofiber/storage/mongodb/v3` | Doküman tabanlı cache |
| SQLite | `github.com/gofiber/storage/sqlite3/v3` | Tek makine, geliştirme |

Hepsi aynı `Get/Set/Delete/Reset/Close` sözleşmesini uygular.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Tek sunuculu bellek storage, yük dengeleyici arkasında tutarsız limit ve oturum sorunları yaratır. Redis gibi paylaşımlı bir backend tüm instance'ların aynı sayacı görmesini sağlar.

PostgreSQL/MySQL, zaten kullandığın veritabanını ikinci bir altyapı kurmadan storage olarak değerlendirmeni sağlar. SQLite geliştirme ortamında sıfır kurulum sunar.

---

## 3. Nasıl Yapılır?

### Redis

```go
import "github.com/gofiber/storage/redis/v3"

store := redis.New(redis.Config{
    Host:     "127.0.0.1",
    Port:     6379,
    Password: os.Getenv("REDIS_PASSWORD"),
    Database: 0,
    Reset:    false,
})
defer store.Close()

// Mevcut go-redis client'ından da oluşturulabilir
// store := redis.NewFromConnection(existingClient)
```

### PostgreSQL

```go
import "github.com/gofiber/storage/postgres/v3"

store := postgres.New(postgres.Config{
    Host:     "localhost",
    Port:     5432,
    Database: "fiber_storage",
    Username: "postgres",
    Password: os.Getenv("PG_PASSWORD"),
    SSLMode:  "disable",
    Table:    "fiber_storage",
})
```

Connection URI ile:

```go
store := postgres.New(postgres.Config{
    ConnectionURI: os.Getenv("DATABASE_URL"),
})
```

### MySQL

```go
import "github.com/gofiber/storage/mysql/v3"

store := mysql.New(mysql.Config{
    Host:     "127.0.0.1",
    Port:     3306,
    Database: "fiber_storage",
    Username: "root",
    Password: os.Getenv("MYSQL_PASSWORD"),
})
```

### MongoDB

```go
import "github.com/gofiber/storage/mongodb/v3"

store := mongodb.New(mongodb.Config{
    ConnectionURI: "mongodb://localhost:27017",
    Database:      "fiber",
    Collection:    "storage",
})
```

### SQLite

```go
import "github.com/gofiber/storage/sqlite3/v3"

store := sqlite3.New(sqlite3.Config{
    Database: "./data/fiber.db",
    Table:    "fiber_storage",
})
```

### Ortak kullanım örneği

```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/storage/redis/v3"
)

func main() {
    store := redis.New(redis.Config{Host: "127.0.0.1", Port: 6379})
    defer store.Close()

    _ = store.Set("sayac", []byte("42"), time.Hour)

    app := fiber.New()
    app.Get("/sayac", func(c fiber.Ctx) error {
        val, err := store.Get("sayac")
        if err != nil {
            return err
        }
        return c.SendString(string(val))
    })
    log.Fatal(app.Listen(":3000"))
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Docker ile Redis başlat: `docker run -d -p 6379:6379 redis:7`
2. Redis sürücüsüyle `Set/Get` test et.
3. Aynı kodu SQLite sürücüsüne geçirip dosya tabanlı saklamayı dene.
4. Her iki sürücüde de `Keys()` (destekleyen sürücülerde) ile anahtar listesini kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Redis şifresini kodda sabitlemek | Ortam değişkeni veya secret manager kullan |
| PostgreSQL tablo adını varsayılan bırakıp çakışma yaşamak | `Table` alanını projeye özel adlandır |
| SQLite dosya yolunu göreli bırakmak | Mutlak yol veya `data/` klasörü oluştur |
| MongoDB collection adını unutmak | Config'de `Collection` belirt |
| Üretimde SQLite kullanmak (çok instance) | Tek process geliştirme için uygun; prod'da Redis/PostgreSQL tercih et |

---

## 6. Mini Quiz

**S1:** Yük dengeleyici arkasında rate limit için hangi sürücü en uygun?

**S2:** Zaten PostgreSQL kullanan bir projede ikinci altyapı kurmadan storage için ne seçilir?

**S3:** `redis.NewFromConnection` ne zaman kullanılır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Redis (paylaşımlı, hızlı key-value)
**C2:** PostgreSQL storage sürücüsü
**C3:** Uygulamada zaten go-redis client varsa bağlantıyı paylaşmak için

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Beş sürücüden en az ikisini (Redis + SQLite önerilir) aynı `fiber.Storage` tipine atayıp ortak bir test fonksiyonu yaz: `Set → Get → Delete` akışını doğrula.

---

## Sonraki Ders

→ [Ders 2.8.3 — Memcache, S3, DynamoDB, etcd, NATS, Badger, ClickHouse](08-03-memcache-s3-dynamodb-etcd-nats-badger-clickhouse.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
