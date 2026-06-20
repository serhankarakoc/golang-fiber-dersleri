# Ders 4.1.3 — cmd/api/main.go — giriş noktası

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.1.2

---

## 1. Bu Nedir?

`cmd/api/main.go`, TaskFlow uygulamasının **giriş noktasıdır** — program buradan başlar.

**Benzetme:** Bir fabrikanın ana güç düğmesi. Düğmeye basınca config yüklenir, veritabanı bağlanır, route'lar kayıt edilir, sunucu dinlemeye başlar.

`main` paketinin görevi **orkestrasyon**dur: bileşenleri bir araya getirir, kendisi iş kuralı içermez.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

`main.go` şişerse:
- Test edilemez (main paketi test edilemez kolayca).
- Graceful shutdown, signal handling dağınık kalır.
- Birden fazla binary (api, worker, migrate) tek dosyada karışır.

`cmd/api/` ve `cmd/worker/` gibi ayrı giriş noktaları monorepo'da yaygındır.

---

## 3. Nasıl Yapılır?

```go
// cmd/api/main.go
package main

import (
    "context"
    "log"
    "os"
    "os/signal"
    "syscall"
    "time"

    "github.com/gofiber/fiber/v3"
    "github.com/jackc/pgx/v5/pgxpool"
    "github.com/you/taskflow/internal/config"
    "github.com/you/taskflow/internal/handler"
    "github.com/you/taskflow/internal/repository"
    "github.com/you/taskflow/internal/service"
)

func main() {
    cfg, err := config.Load()
    if err != nil {
        log.Fatal("config:", err)
    }

    ctx := context.Background()
    pool, err := pgxpool.New(ctx, cfg.DatabaseURL)
    if err != nil {
        log.Fatal("db:", err)
    }
    defer pool.Close()

    taskRepo := repository.NewPostgresTaskRepo(pool)
    taskSvc := service.NewTaskService(taskRepo)
    taskH := handler.NewTaskHandler(taskSvc)

    app := fiber.New(fiber.Config{
        AppName: "TaskFlow API",
    })

    v1 := app.Group("/v1")
    v1.Get("/health", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"status": "ok"})
    })
    v1.Post("/tasks", taskH.Create)
    v1.Get("/tasks/:id", taskH.GetByID)

    // Graceful shutdown
    quit := make(chan os.Signal, 1)
    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)

    go func() {
        log.Printf("TaskFlow :%s dinleniyor", cfg.Port)
        if err := app.Listen(":" + cfg.Port); err != nil {
            log.Fatal(err)
        }
    }()

    <-quit
    log.Println("kapanıyor...")
    shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()
    _ = app.ShutdownWithContext(shutdownCtx)
}
```

**Kural:** `main.go` içinde SQL veya karmaşık iş kuralı yazma — sadece wiring.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `main.go`'yu yaz ve çalıştır: `go run ./cmd/api`
2. Health check:

```bash
curl http://localhost:3000/v1/health
```

3. `Ctrl+C` ile kapat; "kapanıyor..." logunu gör.
4. Bilerek yanlış `DATABASE_URL` ver; başlangıçta anlamlı hata mesajı al.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| main.go'da 500+ satır kod | Wiring dışındaki her şeyi internal/ altına taşı |
| Signal handling olmadan deploy | SIGTERM'de graceful shutdown ekle |
| Hata durumunda `log.Println` ile devam | Kritik hatalarda `log.Fatal` veya return |
| Context olmadan DB bağlantısı | `context.Background()` veya signal ctx kullan |

---

## 6. Mini Quiz

**S1:** main paketinin rolü nedir?

**S2:** Graceful shutdown neden önemli?

**S3:** Route tanımları main'de mi kalmalı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Bileşenleri birleştirip uygulamayı başlatmak
**C2:** Aktif isteklerin tamamlanmasına izin verir; veri kaybını önler
**C3:** Mümkünse `internal/handler` veya `internal/router` paketine taşı

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`internal/router/router.go` oluştur; `main.go` sadece `router.Setup(app, deps)` çağırsın. main.go 50 satırın altında kalsın.

---

## Sonraki Ders

→ [Ders 4.1.4 — internal/](01-04-internal-disa-kapali-paketler.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
