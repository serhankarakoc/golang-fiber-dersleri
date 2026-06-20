# Ders 3.1.4 — Middleware sıralaması — neden önemli? (Logger → Auth → Handler)

🟢 **Seviye** | **Süre:** ~25 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.3

---

## 1. Bu Nedir?

Middleware **kayıt sırası** = çalışma sırası. İlk eklenen, istekte **en dış** katmandır.

Önerilen üretim sırası:

```
Logger → Recover → RequestID → CORS → Auth → Limiter → Handler
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Yanlış sıra gerçek sorun üretir:
- **Auth, Logger'dan önce:** Yetkisiz istekler loglanmaz
- **Recover, Logger'dan sonra:** Panic logu eksik kalır
- **CORS, Auth'dan sonra:** Preflight (OPTIONS) auth'a takılır

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/logger"
    "github.com/gofiber/fiber/v3/middleware/recover"
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

app := fiber.New()
app.Use(recover.New())   // panic yakalama — erken
app.Use(requestid.New())
app.Use(logger.New())    // tüm istekleri gör
// app.Use(jwt veya keyauth...) // auth
app.Get("/api/data", handler)
```

**Kural:** Observability (log, trace, request ID) **auth'dan önce**; iş mantığı **en sonda**.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-1-4 -Force
cd alistirmalar/ders-3-1-4
go mod init ders-3-1-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **neden önemli? (Logger → Auth → Handler)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Logger'ı en sona koymak | Logger'ı route'lardan hemen önce ama recover'dan sonra koy |
| OPTIONS isteğini auth'a zorlamak | CORS'u auth'dan önce veya auth'da OPTIONS muaf tut |
| Middleware sırasını dokümante etmemek | README'de sırayı sabitle |

---

## 6. Mini Quiz

**S1:** Recover neden Logger'a yakın olmalı?
**S2:** CORS neden auth'dan önce?
**S3:** İlk `app.Use` ne yapar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Panic sonrası düzgün yanıt ve log için
**C2:** Preflight OPTIONS auth gerektirmez
**C3:** En dış middleware olur

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

5 middleware'lik doğru sıra listesi oluştur; her birinin neden o sırada olduğunu 1 cümleyle açıkla.

---

## Sonraki Ders

→ [Ders 3.1.5](01-05-ozel-middleware-yazma-adim-adim.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
