# Ders 2.6.4 — SharedStorage ve SharedStatePrefix

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 2.6.3 (SetJSON / GetJSON)

---

## 1. Bu Nedir?

**SharedStorage**, Fiber uygulamasının paylaşımlı durumunu (state) saklayacağı **arka uç sürücüsünü** tanımlar: bellek, Redis, PostgreSQL vb.

**SharedStatePrefix**, aynı Redis/DB'yi kullanan birden fazla uygulama veya ortam (staging/prod) arasında **anahtar çakışmasını** önleyen isim ön ekindir.

```
Redis (tek instance)
├── taskflow:prod:session:abc123   ← prod uygulaması
├── taskflow:staging:session:xyz   ← staging uygulaması
└── otherapp:prod:cache:item1      ← başka uygulama
```

Günlük hayat analojisi:

> Apartman **ortak depo odası** gibidir: her dairenin (uygulamanın) kutusu etiketlidir (`prefix`). 
> Etiket olmadan komşunun eşyasını alırsın veya yanlış kutuya koyarsın.

---

## 2. Neden Lazım?

| Senaryo | Prefix olmadan | Prefix ile |
|---------|----------------|------------|
| Staging + prod aynı Redis | Staging oturumu prod'da geçerli olabilir | `staging:` / `prod:` izolasyonu |
| Prefork (çoklu process) | Process-local map yeterli değil | SharedStorage tüm worker'lar görür |
| Multi-tenant SaaS | Tenant A verisi Tenant B'ye sızar | `tenant:{id}:` prefix |

TaskFlow'da session, rate-limit sayacı ve cache anahtarları prefix ile adlandırılır.

---

## 3. Nasıl Yapılır?

### Bellek (geliştirme)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/storage/memory/v2"
)

func main() {
    store := memory.New()

    app := fiber.New(fiber.Config{
        SharedStorage:     store,
        SharedStatePrefix: "taskflow:dev:",
    })

    app.Get("/ping", func(c fiber.Ctx) error {
        key := "counter"
        // Prefix otomatik eklenir: taskflow:dev:counter
        n, _ := app.GetInt(key)
        app.Set(key, n+1)
        return c.JSON(fiber.Map{"count": n + 1})
    })

    log.Fatal(app.Listen(":3000"))
}
```

### Redis (üretim)

```go
import "github.com/gofiber/storage/redis/v3"

app := fiber.New(fiber.Config{
    SharedStorage: redis.New(redis.Config{
        Host:     "127.0.0.1",
        Port:     6379,
        Password: "",
        Database: 0,
    }),
    SharedStatePrefix: "taskflow:prod:",
})
```

### Prefix kuralları

| Kural | Örnek | Neden |
|-------|-------|-------|
| Sonuna `:` koy | `myapp:prod:` | Redis key scan ve okunabilirlik |
| Ortam adı ekle | `dev`, `staging`, `prod` | Yanlışlıkla prod verisini silmeyi önler |
| Versiyon ekle (opsiyonel) | `myapp:v2:prod:` | Büyük migration'larda eski key'leri ayır |

### Üretim ipuçları

- Prefork modunda process-local `map` **yeterli değil**; SharedStorage şart.
- Prefix'i ortam değişkeninden al: `fmt.Sprintf("%s:%s:", appName, env)`.
- Redis TTL ile birlikte kullan; sonsuz büyüyen key birikimini önle.

### HTTP testi

```go
func TestSharedStatePrefix(t *testing.T) {
    store := memory.New()
    app := fiber.New(fiber.Config{
        SharedStorage:     store,
        SharedStatePrefix: "test:",
    })

    app.Get("/inc", func(c fiber.Ctx) error {
        v, _ := app.GetInt("hits")
        app.Set("hits", v+1)
        return c.SendString("ok")
    })

    for i := 0; i < 3; i++ {
        resp, err := app.Test(httptest.NewRequest("GET", "/inc", nil))
        if err != nil || resp.StatusCode != 200 {
            t.Fatalf("istek %d başarısız", i+1)
        }
    }
}
```

---

## 4. Dene

### Adım 1 — Proje oluştur

```powershell
mkdir alistirmalar/ders-2-6-4 -Force
cd alistirmalar/ders-2-6-4
go mod init ders-2-6-4
go get github.com/gofiber/fiber/v3@latest
go get github.com/gofiber/storage/memory/v2@latest
```

### Adım 2 — İki prefix ile test

1. Yukarıdaki memory örneğini `main.go`'ya kopyala.
2. `SharedStatePrefix` değerini `app-a:` yap, `go run .` ile `/ping`'e iki kez istek at.
3. Prefix'i `app-b:` yap, sunucuyu yeniden başlat; sayaç **0'dan** başlamalı (izolasyon).

```powershell
curl http://localhost:3000/ping
curl http://localhost:3000/ping
```

### Adım 3 — Redis ile (Docker)

```powershell
docker run -d --name redis-dev -p 6379:6379 redis:7-alpine
```

Redis config'li örneği çalıştır; `redis-cli KEYS 'taskflow:*'` ile key'leri listele.

### Adım 4 — Özet

3 cümle yaz: prefix ne işe yarar, prefork'ta neden gerekli, prod'da hangi driver?

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Prefix sonuna ayırıcı (`:`) koymamak | Tutarlı `app:prod:` formatı kullan |
| SharedStorage olmadan prefork + paylaşımlı state | Memory/Redis driver seç ve test et |
| Staging ve prod'a aynı prefix | Ortam değişkeniyle prefix üret |
| Prefix'i kod içine sabit yazmak | `config.Env` veya `.env`'den oku |
| TTL olmadan session key biriktirmek | Storage driver TTL veya periyodik temizlik |

---

## 6. Mini Quiz

**S1:** `SharedStatePrefix` ne işe yarar?

**S2:** `SharedStorage` olmadan prefork modunda ne olur?

**S3:** Prod Redis'te prefix örneği yaz.

**S4:** İki uygulama aynı Redis'i kullanıyorsa minimum güvenlik önlemi?

**S5:** `app.GetInt(key)` prefix'i otomatik ekler mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Key namespace izolasyonu; uygulama/ortam anahtarlarını ayırır.

**C2:** Her process kendi belleğini görür; paylaşımlı sayaç/session çalışmaz.

**C3:** Örnek: `taskflow:prod:` veya `myapp:v1:prod:`.

**C4:** Farklı prefix + mümkünse farklı Redis DB index veya ACL.

**C5:** Evet; Fiber `SharedStatePrefix + key` olarak saklar.

</details>

---

## 7. Ödev

1. `README.md` oluştur: staging/prod prefix stratejini tablo ile belgele.
2. Ortam değişkeni `APP_ENV` ile prefix üreten `config.go` yaz.
3. İki farklı prefix ile aynı key adının izole kaldığını gösteren test ekle.

---

## Sonraki Ders

→ [Ders 2.6.5 — Services](06-05-services-bagimlilik-ve-yasam-dongusu-yonetimi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->
<!-- el-yazimi -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
