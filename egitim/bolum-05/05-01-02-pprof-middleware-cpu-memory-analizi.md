# Ders 5.1.2 — `pprof` middleware — CPU/memory analizi

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.1.1

---

## 1. Bu Nedir?

**pprof**, Go runtime'ın standart profil aracıdır. Fiber v3'te `middleware/pprof` ile `/debug/pprof/` altında CPU, heap, goroutine ve blok profillerine HTTP üzerinden erişirsin.

Profil = uygulamanın **nerede zaman ve bellek harcadığını** gösteren anlık fotoğraf. Benchmark "ne kadar hızlı" der; pprof "**neden** yavaş" sorusunu yanıtlar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Production'da latency spike veya memory leak gördüğünde log yetmez. pprof şunları sağlar:

- CPU darboğazı: hangi fonksiyon %80 CPU yiyor?
- Heap: hangi allocation path GC baskısı yaratıyor?
- Goroutine: leak var mı, kaç tane bloklanmış?

Fiber middleware entegrasyonu sayesinde ayrı `net/http` sunucusu açmana gerek kalmaz.

---

## 3. Nasıl Yapılır?

### Kurulum ve temel kullanım

```bash
go get github.com/gofiber/fiber/v3/middleware/pprof
```

```go
package main

import (
    "log"
    "runtime"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/pprof"
)

func heavyWork() {
    data := make([]byte, 1<<20) // 1 MiB alloc — profilde görünür
    _ = data
}

func main() {
    app := fiber.New()
    app.Use(pprof.New(pprof.Config{Prefix: "/debug/pprof"}))

    app.Get("/work", func(c fiber.Ctx) error {
        heavyWork()
        return c.SendString("done")
    })

    log.Printf("GOMAXPROCS=%d", runtime.GOMAXPROCS(0))
    log.Fatal(app.Listen(":3000"))
}
```

### Profil alma

```bash
# CPU profili (30 sn)
go tool pprof http://localhost:3000/debug/pprof/profile?seconds=30

# Heap
go tool pprof http://localhost:3000/debug/pprof/heap

# Goroutine
go tool pprof http://localhost:3000/debug/pprof/goroutine
```

pprof interaktif modda `top10`, `list heavyWork`, `web` komutları kullanılır.

### Prod güvenliği

```go
admin := app.Group("/debug", basicAuthMiddleware)
admin.Use(pprof.New())
```

| Endpoint | Ne gösterir |
|----------|-------------|
| `/debug/pprof/profile` | CPU |
| `/debug/pprof/heap` | Bellek |
| `/debug/pprof/goroutine` | Goroutine stack |
| `/debug/pprof/block` | Bloklanma |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Uygulamayı başlat; `/work` endpoint'ine 100 istek at (`hey -n 100 -c 10`).
2. 30 saniyelik CPU profili al; `top10` çıktısını kaydet.
3. Heap profili al; `heavyWork` allocation'ını bul.
4. pprof'u auth olmadan prod'a koyma — sadece lokalde dene.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Prod'da auth'suz pprof açmak | BasicAuth, IP allowlist veya internal network |
| Profil almadan yük oluşturmamak | Gerçek trafik veya load test ile profil al |
| Tek profille kalıcı karar vermek | Farklı yük profillerinde tekrarla |
| pprof ile benchmark'ı karıştırmak | Benchmark regresyon; pprof kök neden |

---

## 6. Mini Quiz

**S1:** CPU profili hangi endpoint'ten alınır?

**S2:** Heap profili neyi gösterir?

**S3:** Prod'da pprof neden kısıtlanmalı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `/debug/pprof/profile?seconds=N`
**C2:** Aktif heap allocation dağılımını
**C3:** Profil endpoint'i hassas runtime bilgisi sızdırır

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Kasıtlı allocation yapan bir handler yaz; heap profilinde `list` ile satır numarasına kadar izle. Bulguyu 1 paragraf raporla.

---

## Sonraki Ders

→ [Ders 5.1.3 — Prefork modu (`EnablePrefork`)](05-01-03-prefork-modu-enableprefork.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
