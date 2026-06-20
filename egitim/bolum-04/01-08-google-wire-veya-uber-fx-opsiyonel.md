# Ders 4.1.8 — google/wire veya uber/fx (opsiyonel)

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.1.7

---

## 1. Bu Nedir?

Büyük projelerde manuel wiring uzayabilir. **google/wire** compile-time DI; **uber/fx** runtime DI framework'üdür.

TaskFlow küçükken manuel wiring yeterli; 20+ bileşen olunca Wire otomatik `wire_gen.go` üretir.

**Not:** Bu ders opsiyonel — önce manuel DI'ı iyi öğren.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

main.go 200 satır wiring içeriyorsa bakım zorlaşır. Wire provider set'leri ile bağımlılık grafiği declarative tanımlanır; derleme zamanında hata yakalanır (eksik provider).

---

## 3. Nasıl Yapılır?

### google/wire örneği

```go
// internal/di/wire.go
//go:build wireinject

package di

import (
    "github.com/google/wire"
    "github.com/jackc/pgx/v5/pgxpool"
    "github.com/you/taskflow/internal/handler"
    "github.com/you/taskflow/internal/repository"
    "github.com/you/taskflow/internal/service"
)

func InitializeApp(pool *pgxpool.Pool) *handler.TaskHandler {
    wire.Build(
        repository.NewPostgresTaskRepo,
        wire.Bind(new(repository.TaskRepository), new(*repository.PostgresTaskRepo)),
        service.NewTaskService,
        handler.NewTaskHandler,
    )
    return nil
}
```

```bash
go install github.com/google/wire/cmd/wire@latest
wire ./internal/di
```

main.go:
```go
taskH := di.InitializeApp(pool)
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-1-8 -Force
cd alistirmalar/ders-4-1-8
go mod init ders-4-1-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **google/wire veya uber/fx (opsiyonel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Küçük projede Wire zorunlu sanmak | Manuel wiring çoğu zaman yeterli |
| wireinject build tag unutmak | //go:build wireinject gerekli |
| Runtime DI ile compile-time DI karıştırmak | Wire compile-time; fx runtime |
| Provider döngüsü oluşturmak | Wire döngüsel bağımlılıkta hata verir |

---

## 6. Mini Quiz

**S1:** Wire ne zaman kod üretir?

**S2:** fx'in farkı?

**S3:** TaskFlow'da hangisi önerilir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** wire komutu çalıştırıldığında, derleme öncesi
**C2:** Runtime lifecycle ve hook yönetimi sunar
**C3:** Başlangıçta manuel; büyüyünce Wire değerlendir

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Wire ile TaskHandler + UserHandler wiring'i yap. wire_gen.go'yu commit et; README'ye wire komutunu ekle.

---

## Sonraki Ders

→ [Ders 4.1.9 — Makefile](01-09-makefile-make-run-make-test-make-build.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
