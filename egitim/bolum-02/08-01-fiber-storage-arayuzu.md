# Ders 2.8.1 — fiber.Storage arayüzü

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.7.9

---

## 1. Bu Nedir?

`fiber.Storage`, Fiber v3'te oturum, önbellek, rate limiter ve CSRF gibi middleware'lerin veriyi kalıcı olarak saklamak için kullandığı **ortak sözleşmedir**. Bir posta kutusu gibi düşün: hangi marka olursa olsun aynı `Get`, `Set`, `Delete` işlemleriyle çalışır.

Arayüz beş temel metod tanımlar:

| Metod | Görev |
|-------|-------|
| `Get(key)` | Anahtarın değerini okur; yoksa `nil, nil` döner |
| `Set(key, val, exp)` | Değer yazar; `exp=0` süresiz demektir |
| `Delete(key)` | Anahtarı siler |
| `Reset()` | Tüm anahtarları temizler |
| `Close()` | Bağlantıları kapatır, GC durdurulur |

v3 ile birlikte her metodun `context.Context` alan karşılığı da vardır: `GetWithContext`, `SetWithContext`, `DeleteWithContext`, `ResetWithContext`.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Middleware kodunu veritabanına bağlamadan yazabilirsin. Geliştirmede bellek (`memory`), üretimde Redis kullanmak için sadece `Storage` alanını değiştirmen yeterlidir.

Bu desen:

- Ortam bazlı yapılandırmayı kolaylaştırır (`STORAGE_BACKEND=redis`)
- Testlerde sahte (mock) storage yazmayı basitleştirir
- 30+ resmi sürücüyü aynı arayüzle birbirinin yerine koymanı sağlar

---

## 3. Nasıl Yapılır?

### Bellek sürücüsü (varsayılan)

```go
package main

import (
    "log"
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/storage/memory/v2"
)

func main() {
    store := memory.New()

    if err := store.Set("kullanici:1", []byte("Serhan"), 10*time.Minute); err != nil {
        log.Fatal(err)
    }

    val, err := store.Get("kullanici:1")
    if err != nil {
        log.Fatal(err)
    }
    log.Printf("deger: %s", val)

    app := fiber.New()
    app.Get("/", func(c fiber.Ctx) error {
        v, _ := store.Get("kullanici:1")
        return c.SendString(string(v))
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Ortam değişkeniyle sürücü seçimi

```go
func newStorage() fiber.Storage {
    switch os.Getenv("STORAGE_BACKEND") {
    case "redis":
        return redis.New(redis.Config{
            Host: os.Getenv("REDIS_HOST"),
            Port: 6379,
        })
    default:
        return memory.New()
    }
}
```

### Özel storage (arayüzü implemente etme)

```go
type MapStorage struct {
    mu   sync.RWMutex
    data map[string][]byte
}

func (s *MapStorage) Get(key string) ([]byte, error) {
    s.mu.RLock()
    defer s.mu.RUnlock()
    v, ok := s.data[key]
    if !ok {
        return nil, nil
    }
    cp := make([]byte, len(v))
    copy(cp, v)
    return cp, nil
}

func (s *MapStorage) Set(key string, val []byte, _ time.Duration) error {
    s.mu.Lock()
    defer s.mu.Unlock()
    cp := make([]byte, len(val))
    copy(cp, val)
    s.data[key] = cp
    return nil
}

// Delete, Reset, Close ve WithContext metodlarını da implemente et
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-2-8-1` klasöründe yukarıdaki bellek örneğini çalıştır.
2. `Get("olmayan")` çağrısının `nil, nil` döndüğünü doğrula.
3. `Set` ile TTL ver; süre dolunca değerin kaybolduğunu gözlemle.
4. `Reset()` sonrası tüm anahtarların silindiğini test et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `Get` hata döndüğünde "anahtar yok" sanmak | `nil, nil` = anahtar yok; gerçek hata ayrı kontrol edilir |
| `Close()` çağırmadan uygulamayı kapatmak | `defer store.Close()` veya shutdown hook kullan |
| Her istekte yeni storage oluşturmak | Tek instance oluştur, middleware'e paylaş |
| v2 storage import yolu kullanmak | v3 sürücüleri: `github.com/gofiber/storage/<driver>/v3` |

---

## 6. Mini Quiz

**S1:** `Get` anahtar bulunamadığında ne döner?

**S2:** `Set`'te `exp` parametresi `0` ise ne olur?

**S3:** Storage arayüzünün middleware'lere sağladığı temel fayda nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `nil, nil` (hata değil, boş sonuç)
**C2:** Süresiz saklama
**C3:** Backend değiştirmeden aynı middleware kodunu kullanma

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`MapStorage` yapısını tamamlayıp `limiter` middleware'ine bağla. Geliştirmede bellek, `.env` ile Redis seçilebilen bir `newStorage()` fonksiyonu yaz.

---

## Sonraki Ders

→ [Ders 2.8.2 — Redis, PostgreSQL, MySQL, MongoDB, SQLite](08-02-redis-postgresql-mysql-mongodb-sqlite.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
