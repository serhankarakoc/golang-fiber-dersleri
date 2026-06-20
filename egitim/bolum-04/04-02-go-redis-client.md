# Ders 4.4.2 — go-redis client

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.4.1

---

## 1. Bu Nedir?

**go-redis/v9**, Go için resmi Redis client'ıdır. Connection pool, context, cluster desteği sunar.

TaskFlow `github.com/redis/go-redis/v9` kullanır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

HTTP handler'dan doğrudan redis-cli çağrılamaz. Typed Go client ile Get/Set/Del operasyonları güvenli yapılır.

---

## 3. Nasıl Yapılır?

```go
// internal/cache/redis.go
package cache

import (
    "context"
    "github.com/redis/go-redis/v9"
)

func NewRedis(url string) (*redis.Client, error) {
    opt, err := redis.ParseURL(url)
    if err != nil {
        return nil, err
    }
    client := redis.NewClient(opt)
    if err := client.Ping(context.Background()).Err(); err != nil {
        return nil, err
    }
    return client, nil
}

// Kullanım
func Example(ctx context.Context, rdb *redis.Client) error {
    return rdb.Set(ctx, "taskflow:task:42", `{"title":"Fiber"}`, 0).Err()
}

val, err := rdb.Get(ctx, "taskflow:task:42").Result()
if err == redis.Nil {
    // cache miss
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-4-4-2 -Force
cd alistirmalar/ders-4-4-2
go mod init ders-4-4-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **go-redis client** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| context.Background her yerde | Request ctx ile timeout |
| redis.Nil'i error sanmak | Cache miss normal durum |
| Client Close unutmak | defer rdb.Close() shutdown'da |
| Key prefix olmadan isim | taskflow: namespace |

---

## 6. Mini Quiz

**S1:** redis.Nil ne?

**S2:** ParseURL ne yapar?

**S3:** Ping neden?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Key bulunamadı (cache miss)
**C2:** REDIS_URL'den option üretir
**C3:** Başlangıçta bağlantı doğrulama

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Redis client'ı DI ile service'e enjekte et; health check'e redis ping ekle.

---

## Sonraki Ders

→ [Ders 4.4.3 — Cache-aside](04-03-cache-aside-pattern.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
