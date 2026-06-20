#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bölüm 5 — 39 ders dosyasını tam Türkçe içerikle yazar (Fiber v3, Go 1.26)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "egitim" / "bolum-05"
SCRIPTS = Path(__file__).resolve().parent

SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)


def L(
    filename: str,
    num: str,
    title: str,
    sure: str,
    prereq: str,
    nedir: str,
    neden: str,
    nasil: str,
    dene: str,
    hatalar: list[tuple[str, str]],
    quiz: list[tuple[str, str]],
    odev: str,
    next_file: str | None,
    next_title: str | None,
) -> tuple[str, str]:
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in hatalar)
    quiz_q = "\n\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_a = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))
    nxt = (
        f"→ [{next_title}]({next_file})"
        if next_file and next_title
        else "→ [Bölüm 5 README](README.md)"
    )
    body = f"""# Ders {num} — {title}

🔴 **Seviye:** İleri  
**Süre:** {sure}  
**Ön koşul:** {prereq}

---

## 1. Bu Nedir?

{nedir}

---

## 2. Neden Lazım?

{neden}

---

## 3. Nasıl Yapılır?

{nasil}

---

## 4. Dene

{dene}

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
{hata_tbl}

---

## 6. Mini Quiz

{quiz_q}

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

{quiz_a}

</details>

---

## 7. Ödev

{odev}

---

## Sonraki Ders

{nxt}
{SIGNATURE}"""
    return filename, body


LESSONS: list[dict] = []

# ── Modül 5.1 — Performans ──────────────────────────────────────────

LESSONS.append(dict(
    filename="05-01-01-fiber-benchmark-go-test-bench.md",
    num="5.1.1",
    title="Fiber benchmark — `go test -bench`",
    sure="~45 dk",
    prereq="Bölüm 0–4; özellikle 1.10 (test) ve 2.1 (Fiber kurulum)",
    nedir="""**Benchmark**, bir kod parçasının ne kadar hızlı çalıştığını ölçen Go test türüdür. `testing.B` ile yazılır; `go test -bench=.` komutu saniye başına işlem sayısını (`ns/op`) raporlar.

Fiber uygulamalarında benchmark genelde `app.Test()` ile HTTP isteği simüle ederek handler throughput'unu ölçer. Bu, "tahmin" değil **ölçüm** üretir.

Analoji: Bisikleti modifiye etmeden önce pistte kronometre tutmak gibidir — hangi parçanın gerçekten hız kazandırdığını ancak böyle görürsün.""",
    neden="""Performans iddiası benchmark olmadan boştur. Şunlar için kritiktir:

- Handler değişikliğinden önce/sonra regresyon yakalamak
- `Immutable`, middleware zinciri, JSON serileştirme gibi ayarların maliyetini karşılaştırmak
- CI'da eşik koyarak yavaşlamayı erken fark etmek

> Ölçmeden optimize edemezsin — önce rakam, sonra karar.""",
    nasil="""### Benchmark dosyası

`handlers_bench_test.go`:

```go
package main

import (
    "net/http/httptest"
    "strings"
    "testing"

    "github.com/gofiber/fiber/v3"
)

func BenchmarkHealthPlain(b *testing.B) {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })

    req := httptest.NewRequest("GET", "/health", nil)
    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        if _, err := app.Test(req); err != nil {
            b.Fatal(err)
        }
    }
}

func BenchmarkHealthJSON(b *testing.B) {
    app := fiber.New()
    app.Get("/api/user", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "id":   42,
            "name": "Ayşe",
            "role": "admin",
        })
    })

    req := httptest.NewRequest("GET", "/api/user", nil)
    b.ReportAllocs()
    b.ResetTimer()

    for i := 0; i < b.N; i++ {
        if _, err := app.Test(req); err != nil {
            b.Fatal(err)
        }
    }
}
```

### Çalıştırma

```bash
go test -bench=. -benchmem -count=3 ./...
go test -bench=BenchmarkHealth -benchtime=5s ./...
```

Çıktı örneği:

```
BenchmarkHealthPlain-8    500000    2841 ns/op    1024 B/op    12 allocs/op
```

| Sütun | Anlam |
|-------|-------|
| `ns/op` | İstek başına nanosaniye (düşük = hızlı) |
| `B/op` | İşlem başına byte tahsisi |
| `allocs/op` | Heap allocation sayısı |

### Karşılaştırmalı benchmark

```go
func BenchmarkImmutableCompare(b *testing.B) {
    run := func(immutable bool) {
        app := fiber.New(fiber.Config{Immutable: immutable})
        app.Post("/echo", func(c fiber.Ctx) error {
            body := c.Body()
            _ = body
            return c.SendStatus(204)
        })
        req := httptest.NewRequest("POST", "/echo", strings.NewReader(`{"x":1}`))
        req.Header.Set("Content-Type", "application/json")
        b.ResetTimer()
        for i := 0; i < b.N; i++ {
            _, _ = app.Test(req)
        }
    }

    b.Run("immutable=false", func(b *testing.B) { run(false) })
    b.Run("immutable=true", func(b *testing.B) { run(true) })
}
```

### CI entegrasyonu ipucu

```bash
go test -bench=. -benchmem -count=5 ./... | tee bench.txt
# benchstat (golang.org/x/perf/cmd/benchstat) ile branch karşılaştırması
```""",
    dene="""1. Yukarıdaki benchmark'ları projene ekle ve `go test -bench=. -benchmem` çalıştır.
2. `Immutable: true/false` ile `allocs/op` farkını not al.
3. Sonuçları `notlarim/5.1.1-benchmark.md` dosyasına tablo halinde yaz.
4. En yavaş benchmark'ı tek satırlık hipotezle açıkla (ör. JSON alloc).
5. `-count=3` ile tekrar çalıştır; sonuçların tutarlı olup olmadığını kontrol et.""",
    hatalar=[
        ("`b.N` döngüsü dışında `app.Test` çağırmak", "Setup döngü dışında; ölçüm `ResetTimer` sonrası"),
        ("Tek çalıştırma ile karar vermek", "`-count=3` veya daha fazla tekrar"),
        ("Prod middleware'i benchmark'ta unutmak", "Gerçek zinciri taklit et"),
        ("Sadece `ns/op` bakmak", "`-benchmem` ile alloc izle"),
    ],
    quiz=[
        ("`b.ReportAllocs()` ne işe yarar?", "İşlem başına bellek tahsis istatistiği üretir"),
        ("Fiber benchmark'ta HTTP nasıl simüle edilir?", "`app.Test(httptest.NewRequest(...))` ile"),
        ("`benchmem` bayrağı ne ekler?", "`B/op` ve `allocs/op` sütunlarını çıktıya ekler"),
    ],
    odev="Aynı endpoint için **plain text**, **JSON** ve **middleware'li** (ör. compress) üç benchmark yaz. En hızlı ve en yavaş olanı yüzde farkıyla raporla.",
    next_file="05-01-02-pprof-middleware-cpu-memory-analizi.md",
    next_title="Ders 5.1.2 — `pprof` middleware — CPU/memory analizi",
))

LESSONS.append(dict(
    filename="05-01-02-pprof-middleware-cpu-memory-analizi.md",
    num="5.1.2",
    title="`pprof` middleware — CPU/memory analizi",
    sure="~40 dk",
    prereq="Ders 5.1.1",
    nedir="""**pprof**, Go runtime'ın standart profil aracıdır. Fiber v3'te `middleware/pprof` ile `/debug/pprof/` altında CPU, heap, goroutine ve blok profillerine HTTP üzerinden erişirsin.

Profil = uygulamanın **nerede zaman ve bellek harcadığını** gösteren anlık fotoğraf. Benchmark "ne kadar hızlı" der; pprof "**neden** yavaş" sorusunu yanıtlar.""",
    neden="""Production'da latency spike veya memory leak gördüğünde log yetmez. pprof şunları sağlar:

- CPU darboğazı: hangi fonksiyon %80 CPU yiyor?
- Heap: hangi allocation path GC baskısı yaratıyor?
- Goroutine: leak var mı, kaç tane bloklanmış?

Fiber middleware entegrasyonu sayesinde ayrı `net/http` sunucusu açmana gerek kalmaz.""",
    nasil="""### Kurulum ve temel kullanım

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
| `/debug/pprof/block` | Bloklanma |""",
    dene="""1. Uygulamayı başlat; `/work` endpoint'ine 100 istek at (`hey -n 100 -c 10`).
2. 30 saniyelik CPU profili al; `top10` çıktısını kaydet.
3. Heap profili al; `heavyWork` allocation'ını bul.
4. pprof'u auth olmadan prod'a koyma — sadece lokalde dene.""",
    hatalar=[
        ("Prod'da auth'suz pprof açmak", "BasicAuth, IP allowlist veya internal network"),
        ("Profil almadan yük oluşturmamak", "Gerçek trafik veya load test ile profil al"),
        ("Tek profille kalıcı karar vermek", "Farklı yük profillerinde tekrarla"),
        ("pprof ile benchmark'ı karıştırmak", "Benchmark regresyon; pprof kök neden"),
    ],
    quiz=[
        ("CPU profili hangi endpoint'ten alınır?", "`/debug/pprof/profile?seconds=N`"),
        ("Heap profili neyi gösterir?", "Aktif heap allocation dağılımını"),
        ("Prod'da pprof neden kısıtlanmalı?", "Profil endpoint'i hassas runtime bilgisi sızdırır"),
    ],
    odev="Kasıtlı allocation yapan bir handler yaz; heap profilinde `list` ile satır numarasına kadar izle. Bulguyu 1 paragraf raporla.",
    next_file="05-01-03-prefork-modu-enableprefork.md",
    next_title="Ders 5.1.3 — Prefork modu (`EnablePrefork`)",
))

LESSONS.append(dict(
    filename="05-01-03-prefork-modu-enableprefork.md",
    num="5.1.3",
    title="Prefork modu (`EnablePrefork`)",
    sure="~40 dk",
    prereq="Ders 5.1.2",
    nedir="""**Prefork**, ana process'in birden fazla **child worker process** fork etmesidir. Fiber v3'te `fiber.ListenConfig{EnablePrefork: true}` ile etkinleştirilir (v2'deki `Config.Prefork` yerine).

Her child kendi bellek alanına sahiptir; OS seviyesinde bağlantı dağıtımı yapılır. Go'nun goroutine modeline **ek** bir paralellik katmanıdır.""",
    neden="""Çok çekirdekli sunucularda tek process bazen CPU'yu tam kullanamaz. Prefork:

- Worker başına izole bellek (bir child crash'i diğerlerini etkilemez)
- Yüksek QPS'te throughput artışı sağlayabilir
- Ancak **paylaşımlı durum** (counter, cache) için SharedState gerekir (5.1.4)

Windows'ta davranış Linux'tan farklı olabilir — test etmeden prod'a alma.""",
    nasil="""### Fiber v3 prefork

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/pid", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"pid": os.Getpid()})
    })

    cfg := fiber.ListenConfig{
        EnablePrefork: true,
    }

    log.Fatal(app.Listen(":3000", cfg))
}
```

### Davranışı gözlemle

```bash
# 20 istek at — farklı PID'ler görmelisin
for i in $(seq 1 20); do curl -s localhost:3000/pid; echo; done
```

### Ne zaman aç/kapa

| Durum | Öneri |
|-------|-------|
| Dev / Windows | Genelde kapalı |
| Linux prod, CPU-bound | Denenebilir |
| In-memory global state | SharedState veya Redis şart |
| WebSocket sticky session | Reverse proxy ayarı gerekir |

### v2 → v3 farkı

```go
// v2 (ESKİ — kullanma)
// fiber.New(fiber.Config{Prefork: true})

// v3
app.Listen(":3000", fiber.ListenConfig{EnablePrefork: true})
```""",
    dene="""1. `EnablePrefork: false` ile `/pid` endpoint'ine 10 istek at; tek PID gör.
2. `EnablePrefork: true` yap; birden fazla PID gör.
3. Global `var counter int` ile hit sayacı dene — prefork'ta tutarsızlık gözlemle.
4. Sonucu `notlarim/5.1.3-prefork.md` dosyasına yaz.""",
    hatalar=[
        ("Prefork + normal State ile global counter", "SharedState veya harici store kullan"),
        ("Windows'ta Linux beklentisi", "OS farklarını dokümante et"),
        ("v2 Prefork config kullanmak", "v3'te ListenConfig.EnablePrefork"),
        ("Prefork'u her projede default açmak", "Profil al; her workload kazanmaz"),
    ],
    quiz=[
        ("Prefork v3'te nerede açılır?", "`fiber.ListenConfig.EnablePrefork`"),
        ("Her child process ne paylaşmaz?", "Ayrı bellek alanı — normal app.State senkron değil"),
        ("PID endpoint testi ne kanıtlar?", "Birden fazla worker process'in aktif olduğunu"),
    ],
    odev="Prefork açık/kapalı iki modda `wrk` veya `hey` ile 30 saniyelik throughput karşılaştırması yap. CPU core sayısı ve RPS tablosu yaz.",
    next_file="05-01-04-sharedstate-ile-prefork-safe-durum.md",
    next_title="Ders 5.1.4 — SharedState ile prefork-safe durum",
))

LESSONS.append(dict(
    filename="05-01-04-sharedstate-ile-prefork-safe-durum.md",
    num="5.1.4",
    title="SharedState ile prefork-safe durum",
    sure="~45 dk",
    prereq="Ders 5.1.3; 2.6.2",
    nedir="""**SharedState**, `SharedStorage` backend üzerinden prefork-safe paylaşımlı durum sağlar. Worker process'ler aynı key space'i görür; normal `app.State()` ise process-local kalır.

Analoji: Prefork'ta her garson (worker) kendi not defterini tutar. SharedState, ortak duvar tahtasıdır — herkes aynı sayıyı görür.""",
    neden="""Prefork açıkken rate limit, global counter, distributed lock gibi ihtiyaçlar process-local State ile **bozulur**. SharedState:

- Cross-worker hit counter
- Feature flag senkronizasyonu
- Basit paylaşımlı cache metadata

Prod'da bellek yerine Redis gibi SharedStorage tercih edilir.""",
    nasil="""### Memory backend (geliştirme)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/storage/memory/v2"
)

func main() {
    app := fiber.New(fiber.Config{
        SharedStorage: memory.New(),
    })

    app.Get("/hits", func(c fiber.Ctx) error {
        ss := app.SharedState()
        raw, _ := ss.Get("hits")
        hits, _ := raw.(int)
        hits++
        _ = ss.Set("hits", hits)
        return c.JSON(fiber.Map{"hits": hits, "pid": c.IP()})
    })

    log.Fatal(app.Listen(":3000", fiber.ListenConfig{EnablePrefork: true}))
}
```

### Redis (üretim)

```go
import "github.com/gofiber/storage/redis/v3"

app := fiber.New(fiber.Config{
    SharedStorage: redis.New(redis.Config{
        Host: "127.0.0.1",
        Port: 6379,
    }),
    SharedStatePrefix: "myapp:",
})
```

### State vs SharedState

| API | Kapsam | Prefork-safe |
|-----|--------|--------------|
| `app.State()` | Tek process | Hayır |
| `app.SharedState()` | Tüm worker'lar | Evet (storage ile) |

Read-modify-write race için storage atomic operasyonları veya uygulama kilidi düşün.""",
    dene="""1. Prefork + normal State ile counter dene — tutarsız sonuç al.
2. Aynı endpoint'i SharedState ile kur — tutarlı counter gör.
3. İki terminalden eşzamanlı istek at; farkı kaydet.
4. Redis backend'e geçiş planını 5 maddede yaz.""",
    hatalar=[
        ("SharedStorage olmadan SharedState", "Config.SharedStorage zorunlu"),
        ("Race condition — read-modify-write", "Atomic incr veya lock pattern"),
        ("Dev memory store'u prod'da bırakmak", "Redis/etcd gibi kalıcı backend"),
        ("Key çakışması multi-tenant", "SharedStatePrefix kullan"),
    ],
    quiz=[
        ("SharedState ne çözer?", "Çoklu process arası paylaşımlı durum"),
        ("Hangi config gerekir?", "SharedStorage (+ opsiyonel SharedStatePrefix)"),
        ("app.State prefork'ta güvenilir mi?", "Hayır — process-local"),
    ],
    odev="Redis SharedStorage ile cross-worker counter kur. Prefork açıkken 1000 istek sonrası counter değerini doğrula.",
    next_file="05-01-05-immutable-config-bellek-kopyalama.md",
    next_title="Ders 5.1.5 — `Immutable` config — bellek kopyalama",
))

LESSONS.append(dict(
    filename="05-01-05-immutable-config-bellek-kopyalama.md",
    num="5.1.5",
    title="`Immutable` config — bellek kopyalama",
    sure="~35 dk",
    prereq="Ders 5.1.4; 2.1.6",
    nedir="""**Immutable**, Fiber'ın `Ctx` içindeki geçici buffer'ları (body, params, headers) güvenli kullanman için **kopyalama** stratejisi uygular. `fiber.Config{Immutable: true}` ile açılır.

Kapalıyken dönen slice'lar request buffer'ına referans olabilir; handler bittikten veya sonraki istek gelince **bozulabilir**. Immutable açıkken kopya döner — güvenli ama maliyetli.""",
    neden="""Performans optimizasyonu ile doğruluk arasında trade-off:

- Body'yi goroutine'e taşıyorsan → Immutable veya explicit copy şart
- Benchmark'ta `allocs/op` artışı görürsün — bilinçli kabul
- Data race ve hayalet veri bug'larını önler

İleri seviyede: ne zaman açık, ne zaman kapalı — benchmark ile karar.""",
    nasil="""### Temel kullanım

```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo/:id", func(c fiber.Ctx) error {
    id := c.Params("id")      // güvenli kopya
    body := string(c.Body())  // kopyalanmış içerik
    return c.JSON(fiber.Map{"id": id, "len": len(body)})
})
```

### Async goroutine tuzağı

```go
// YANLIŞ — Immutable kapalıyken body bozulabilir
app.Post("/async-bad", func(c fiber.Ctx) error {
    body := c.Body()
    go func() {
        time.Sleep(time.Second)
        log.Println(string(body)) // hayalet veri riski
    }()
    return c.SendStatus(202)
})

// DOĞRU — Immutable true VEYA copy
app.Post("/async-good", func(c fiber.Ctx) error {
    body := append([]byte(nil), c.Body()...)
    go func(b []byte) {
        time.Sleep(time.Second)
        log.Println(string(b))
    }(body)
    return c.SendStatus(202)
})
```

### Benchmark karşılaştırması (5.1.1 ile birlikte)

```go
func BenchmarkBodyRead(b *testing.B) {
    for _, imm := range []bool{false, true} {
        b.Run(fmt.Sprintf("imm=%v", imm), func(b *testing.B) {
            app := fiber.New(fiber.Config{Immutable: imm})
            app.Post("/", func(c fiber.Ctx) error {
                _ = c.Body()
                return c.SendStatus(204)
            })
            req := httptest.NewRequest("POST", "/", strings.NewReader("payload"))
            b.ReportAllocs()
            for i := 0; i < b.N; i++ {
                _, _ = app.Test(req)
            }
        })
    }
}
```""",
    dene="""1. `Immutable: false` ile body'yi goroutine'e taşı — bozulmayı gözlemle.
2. `Immutable: true` ile tekrarla — tutarlı çıktı al.
3. Benchmark ile alloc farkını ölç.
4. Hangi endpoint'lerde Immutable zorunlu olduğunu listele.""",
    hatalar=[
        ("Body bytes'ını global slice'ta tutmak", "Explicit copy veya Immutable"),
        ("Immutable açınca maliyeti unutmak", "Benchmark ile ölç"),
        ("Tüm uygulamada körü körüne açmak", "Riskli handler'lara odaklan"),
        ("GetString/GetBytes yardımcılarını karıştırmak", "2.4.21 dersine bak"),
    ],
    quiz=[
        ("Immutable'ın temel amacı?", "Geçici buffer referans riskini azaltmak"),
        ("Ne zaman özellikle gerekir?", "Veriyi handler ömrü dışına taşıdığında"),
        ("Performans etkisi?", "Ek kopya → daha fazla allocation"),
    ],
    odev="Aynı endpoint için immutable açık/kapalı iki profil; bellek, doğruluk ve RPS farklarını kısa raporla.",
    next_file="05-01-06-syncpool-fiberin-dahili-kullanimi.md",
    next_title="Ders 5.1.6 — `sync.Pool` — Fiber'ın dahili kullanımı",
))

LESSONS.append(dict(
    filename="05-01-06-syncpool-fiberin-dahili-kullanimi.md",
    num="5.1.6",
    title="`sync.Pool` — Fiber'ın dahili kullanımı",
    sure="~40 dk",
    prereq="Ders 5.1.5; 2.5.10",
    nedir="""**sync.Pool**, geçici nesneleri yeniden kullanarak GC baskısını azaltan Go standard library yapısıdır. Fiber dahili olarak `Ctx`, buffer ve yardımcı struct'lar için pool kullanır.

Pool bir cache değildir — GC veya pool temizliğinde nesneler silinebilir. Amaç: **sık allocate/free** döngüsünde maliyeti düşürmek.""",
    neden="""Yüksek QPS API'lerde allocation tail latency'yi şişirir. Fiber'ın pool kullanımını anlamak:

- Kendi handler'larında pool pattern uygulayabilirsin (2.5.10)
- Fiber upgrade sonrası alloc regresyonunu yorumlayabilirsin
- Pool'u yanlış kullanım (reset unutma) data leak yaratır""",
    nasil="""### Fiber dahili felsefe

Fiber fasthttp tabanlıdır; request/response buffer'ları pool'dan gelir. Sen de benzer pattern kullanabilirsin:

```go
var orderPool = sync.Pool{New: func() any {
    return new(CreateOrder)
}}

type CreateOrder struct {
    ProductID string `json:"product_id"`
    Qty       int    `json:"qty"`
}

app.Post("/orders", func(c fiber.Ctx) error {
    in := orderPool.Get().(*CreateOrder)
    defer func() {
        *in = CreateOrder{} // reset — kritik!
        orderPool.Put(in)
    }()
    if err := c.Bind().Body(in); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"ok": true, "product": in.ProductID})
})
```

### Pool kuralları

| Kural | Neden |
|-------|-------|
| Put öncesi zero value reset | Eski veri sızıntısı önlenir |
| Request scope dışına taşıma | Pool nesnesi başka istekte reuse edilir |
| Pool = kalıcı depo değil | Nesne kaybolabilir |

### Benchmark

```bash
go test -bench=BenchmarkOrder -benchmem ./...
# poolsuz vs pool'lu karşılaştır
```""",
    dene="""1. Aynı bind handler'ı pool'lu ve poolsuz yaz.
2. `go test -bench` ile `allocs/op` farkını ölç.
3. Reset unutarak kasıtlı bug oluştur — veri sızıntısını gözlemle.
4. pprof heap ile allocation azalışını doğrula.""",
    hatalar=[
        ("Reset etmeden pool'a geri koymak", "Struct'ı zero value'ya sıfırla"),
        ("Pool pointer'ını goroutine'e taşımak", "Request scope içinde kullan"),
        ("Pool'u global cache sanmak", "Geçici nesne reuse — kalıcı state değil"),
        ("Her struct için körü körüne pool", "Benchmark ile kazanç doğrula"),
    ],
    quiz=[
        ("sync.Pool ne sağlar?", "Geçici obje yeniden kullanımı, daha az allocation"),
        ("Put öncesi ne yapılmalı?", "Struct reset / temizleme"),
        ("Fiber neden pool kullanır?", "Request buffer ve ctx reuse ile GC baskısını azaltmak"),
    ],
    odev="Bind + pool + validation pipeline için benchmark raporu hazırla; poolsuz ve pool'lu `allocs/op` tablosu ekle.",
    next_file="05-01-07-buffered-streaming-buyuk-dosya-yanit.md",
    next_title="Ders 5.1.7 — Buffered streaming — büyük dosya/yanıt",
))

LESSONS.append(dict(
    filename="05-01-07-buffered-streaming-buyuk-dosya-yanit.md",
    num="5.1.7",
    title="Buffered streaming — büyük dosya/yanıt",
    sure="~40 dk",
    prereq="Ders 5.1.6; 2.4.15",
    nedir="""**Buffered streaming**, büyük yanıtları bellekte biriktirmeden parça parça göndermektir. Fiber v3'te `SendStream`, `SendStreamWriter` ve `SendFile` bu ihtiyacı karşılar.

1 GB CSV'yi `[]byte` olarak üretmek OOM riski taşır; stream ile sabit bellek kullanırsın.""",
    neden="""Performans ve ölçeklenebilirlik için:

- Export, log tail, video chunk, AI token stream
- TTFB (Time To First Byte) iyileşir — istemci erken veri alır
- Reverse proxy timeout'larında tam buffer bekleme riski azalır""",
    nasil="""### SendStreamWriter

```go
app.Get("/export.csv", func(c fiber.Ctx) error {
    c.Set("Content-Type", "text/csv")
    return c.SendStreamWriter(func(w *bufio.Writer) {
        w.WriteString("id,name\\n")
        for i := 0; i < 100_000; i++ {
            fmt.Fprintf(w, "%d,urun-%d\\n", i, i)
            if i%1000 == 0 {
                w.Flush() // periyodik flush — TTFB için
            }
        }
        w.Flush()
    })
})
```

### io.Reader ile SendStream

```go
app.Get("/file", func(c fiber.Ctx) error {
    f, err := os.Open("large.bin")
    if err != nil {
        return err
    }
    defer f.Close()
    return c.SendStream(f)
})
```

### SendFile + range

```go
app.Get("/video/:name", func(c fiber.Ctx) error {
    return c.SendFile("./static/"+c.Params("name"), fiber.SendFile{
        Compress: false,
    })
})
```

| API | Kullanım |
|-----|----------|
| `SendStreamWriter` | Programatik üretim, flush kontrolü |
| `SendStream` | Mevcut io.Reader |
| `SendFile` | Disk dosyası, byte-range |""",
    dene="""1. 100k satırlık CSV'yi stream ile üret; `curl -N` ile chunk gecikmesini gör.
2. Aynı veriyi `[]byte` biriktirip gönder — bellek farkını `pprof heap` ile karşılaştır.
3. Flush aralığını 100 vs 1000 satır yap; TTFB farkını not al.""",
    hatalar=[
        ("Flush etmeden buffer'da tutmak", "Gerçek zamanlı akış için periyodik flush"),
        ("Stream bitmeden connection kapatmak", "Writer callback tamamlanana kadar bekle"),
        ("Compress + stream uyumsuzluğu", "Büyük binary'de compress kapatmayı değerlendir"),
        ("Context cancel'i stream'de yok saymak", "c.Context().Done() ile kes"),
    ],
    quiz=[
        ("SendStreamWriter ne zaman?", "Programatik, kontrollü chunk üretiminde"),
        ("Flush neden önemli?", "Buffer dolmadan istemciye veri gitmesi için"),
        ("SendFile avantajı?", "OS sendfile, byte-range desteği"),
    ],
    odev="10.000 satırlık CSV'yi SendStreamWriter ile üret; bellek profilini poolsuz buffer yaklaşımıyla karşılaştır.",
    next_file="05-01-08-connection-pooling-ve-keep-alive.md",
    next_title="Ders 5.1.8 — Connection pooling ve keep-alive",
))

LESSONS.append(dict(
    filename="05-01-08-connection-pooling-ve-keep-alive.md",
    num="5.1.8",
    title="Connection pooling ve keep-alive",
    sure="~35 dk",
    prereq="Ders 5.1.7; 2.7",
    nedir="""**Connection pooling**, HTTP istemcisinin TCP bağlantılarını yeniden kullanmasıdır. **Keep-alive** (`Connection: keep-alive`) aynı TCP üzerinde birden fazla istek göndermeyi sağlar.

Fiber client (`AcquireClient`) fasthttp tabanlı pool yönetir; outbound microservice çağrılarında latency düşer.""",
    neden="""Her istekte yeni TCP + TLS handshake pahalıdır:

- Microservice mesh'te binlerce internal call
- DB connection pool ayrı konu; HTTP pool da benzer mantık
- Keep-alive kapalıysa QPS tavanı erken gelir""",
    nasil="""### Fiber v3 client pool

```go
client := fiber.AcquireClient()
defer fiber.ReleaseClient(client)

client.SetBaseURL("http://api.internal:8080")
client.SetKeepAlive(true)
client.SetMaxConnsPerHost(256)
client.SetReadTimeout(5 * time.Second)

app.Get("/proxy/users", func(c fiber.Ctx) error {
    status, body, err := client.Get("/users")
    if err != nil {
        return err
    }
    c.Status(status)
    return c.Send(body)
})
```

### HostClient / LBClient (2.7.5)

```go
hc := fiber.NewHostClient(fiber.HostClientConfig{
    Host: "http://backend-a:8080",
})
// Yük dengeleme için LBClient
```

### Sunucu tarafı keep-alive

Fiber varsayılan olarak keep-alive destekler. Reverse proxy (nginx) `proxy_http_version 1.1` ve `Connection ""` ayarlarını kontrol et.

| Ayar | Etki |
|------|------|
| `SetKeepAlive(true)` | Bağlantı reuse |
| `SetMaxConnsPerHost` | Host başına eşzamanlı conn limiti |
| `SetReadTimeout` | Takılı conn önleme |""",
    dene="""1. Keep-alive açık/kapalı iki client profili ile 1000 istek süresini ölç.
2. `ss -tan | grep :8080` ile ESTABLISHED conn sayısını izle.
3. MaxConnsPerHost düşür — throttling davranışını gözlemle.""",
    hatalar=[
        ("Her handler'da yeni http.Client", "AcquireClient + ReleaseClient pattern"),
        ("ReleaseClient unutmak", "defer ile serbest bırak"),
        ("Timeout ayarsız pool", "Read/Write timeout zorunlu"),
        ("Proxy keep-alive uyumsuzluğu", "nginx/haproxy config kontrol"),
    ],
    quiz=[
        ("Keep-alive ne kazandırır?", "TCP/TLS handshake tekrarını azaltır"),
        ("AcquireClient neden?", "Fiber client pool reuse"),
        ("MaxConnsPerHost ne yapar?", "Host başına conn üst sınırı"),
    ],
    odev="3 downstream servise LBClient ile round-robin proxy yaz; conn reuse metriklerini logla.",
    next_file="05-01-09-load-testing-k6-vegeta.md",
    next_title="Ders 5.1.9 — Load testing: `k6`, `vegeta`",
))

LESSONS.append(dict(
    filename="05-01-09-load-testing-k6-vegeta.md",
    num="5.1.9",
    title="Load testing: `k6`, `vegeta`",
    sure="~50 dk",
    prereq="Ders 5.1.8",
    nedir="""**Load testing**, sistemin hedef yük altındaki davranışını ölçer: RPS, latency dağılımı (p50/p95/p99), hata oranı. **k6** (JavaScript senaryoları) ve **vegeta** (CLI HTTP hammer) yaygın araçlardır.

Benchmark tek fonksiyon ölçer; load test **tüm stack**'i (network, OS, Fiber, DB) ölçer.""",
    neden="""Production'a çıkmadan önce:

- Kapasite planlama (kaç pod yeterli?)
- Regresyon: deploy sonrası p99 şişti mi?
- Breaking point: sistem nerede kırılıyor?

Fiber'ın yüksek throughput iddiasını load test doğrular.""",
    nasil="""### vegeta ile hızlı test

```bash
echo "GET http://localhost:3000/health" | vegeta attack -duration=30s -rate=1000 | vegeta report
echo "GET http://localhost:3000/api/users" | vegeta attack -duration=60s -rate=500 -workers=50 | vegeta plot > plot.html
```

### k6 senaryosu

`load.js`:

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 100 },
    { duration: '1m', target: 500 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<200'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const res = http.get('http://localhost:3000/api/items');
  check(res, { 'status 200': (r) => r.status === 200 });
  sleep(0.1);
}
```

```bash
k6 run load.js
```

### Fiber test hedefi

```go
app.Get("/api/items", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"items": []int{1, 2, 3}})
})
```

| Metrik | Hedef (örnek) |
|--------|---------------|
| p95 latency | < 200 ms |
| Error rate | < %1 |
| RPS | SLA'ya göre |""",
    dene="""1. Health endpoint'e vegeta ile 30s / 1000 RPS testi çalıştır.
2. k6 stages ile ramp-up/down dene; p95 grafiğini kaydet.
3. Prefork açık/kapalı aynı testi tekrarla — tablo karşılaştır.
4. p99 şişmesi görürsen pprof al (5.1.2).""",
    hatalar=[
        ("Lokalde prod ayarları test etmemek", "Prod-like config ile test"),
        ("Sadece ortalama latency bakmak", "p95/p99 tail latency kritik"),
        ("DB/mock olmadan yanlış hedef", "Gerçekçi downstream simülasyonu"),
        ("Warm-up olmadan ölçüm", "İlk saniyeleri rapordan çıkar"),
    ],
    quiz=[
        ("vegeta ne üretir?", "HTTP attack + latency/throughput raporu"),
        ("k6 thresholds ne işe yarar?", "Test geçti/kaldı kriteri (SLO)"),
        ("Load test vs benchmark?", "Load test tüm sistem; benchmark tek kod parçası"),
    ],
    odev="k6 ile 3 aşamalı senaryo yaz; prefork on/off RPS ve p95 tablosu + 1 paragraf yorum ekle.",
    next_file="05-01-10-go-126-simd-vektor-islemleri-deneysel.md",
    next_title="Ders 5.1.10 — Go 1.26 SIMD — vektör işlemleri (deneysel)",
))

LESSONS.append(dict(
    filename="05-01-10-go-126-simd-vektor-islemleri-deneysel.md",
    num="5.1.10",
    title="Go 1.26 SIMD — vektör işlemleri (deneysel)",
    sure="~45 dk",
    prereq="Ders 5.1.9",
    nedir="""**SIMD** (Single Instruction Multiple Data), tek CPU komutuyla birden fazla veri elemanını işler. Go 1.26 ile **deneysel vektör işlemleri** compiler/runtime tarafında gelişmektedir — henüz her workload otomatik hızlanmaz.

Fiber handler'larında SIMD doğrudan API değildir; **hot loop**'larınız (JSON parse, checksum, image resize) compiler optimizasyonundan faydalanabilir.""",
    neden="""CPU-bound microservice'lerde vektörleştirme:

- Döngü ağırlıklı numerik işlemlerde throughput artışı
- Benchmark ile doğrulanmadan varsayım yapma
- Deneysel özellik — Go sürüm notlarını takip et""",
    nasil="""### Basit vektör toplama (benchmark)

```go
func sumScalar(a []float64) float64 {
    var s float64
    for _, v := range a {
        s += v
    }
    return s
}

func BenchmarkSum(b *testing.B) {
    data := make([]float64, 1_000_000)
    for i := range data {
        data[i] = float64(i)
    }
    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        sumScalar(data)
    }
}
```

```bash
GOEXPERIMENT=simd go test -bench=BenchmarkSum -count=5
go test -bench=BenchmarkSum -count=5
# Go 1.26+ sürüm notlarına göre karşılaştır
```

### Fiber bağlamında

SIMD Fiber'ın HTTP parse katmanında runtime tarafından kullanılabilir; senin kodunda:

- Allocation azalt (sync.Pool, stream)
- Hot path'i benchmark + pprof ile bul
- `GOEXPERIMENT` bayraklarını CI'da dokümante et

| Adım | Araç |
|------|------|
| Hot loop bul | pprof CPU |
| Önce/sonra | go test -bench |
| Prod | Deneysel bayrakları staging'de dene |""",
    dene="""1. 1M elemanlı float slice toplama benchmark'ı yaz.
2. Go 1.26 ile normal vs experiment (sürüm notlarındaki bayrak) karşılaştır.
3. Fiber handler içinde ağır döngü simüle et — fark var mı not al.
4. Sonuçları "deneysel — prod'a almadan önce doğrula" uyarısıyla raporla.""",
    hatalar=[
        ("SIMD = otomatik 10x hız sanmak", "Her kod path vektörleşmez"),
        ("Deneysel bayrağı prod'da körü körüne açmak", "Staging benchmark şart"),
        ("Micro-opt before profile", "Önce pprof, sonra SIMD denemesi"),
        ("Go sürüm notlarını okumamak", "1.26 experimental API değişebilir"),
    ],
    quiz=[
        ("SIMD ne yapar?", "Tek komutla çoklu veri elemanı işler"),
        ("Fiber'da SIMD nasıl etkiler?", "Dolaylı — runtime/compiler hot path optimizasyonu"),
        ("Neden deneysel?", "API ve davranış sürümler arası evrilebilir"),
    ],
    odev="CPU-bound handler + benchmark raporu; Go 1.26 release notes'tan SIMD maddesini özetle ve test sonucunla ilişkilendir.",
    next_file="05-02-01-listenconfig-tum-alanlar.md",
    next_title="Ders 5.2.1 — `ListenConfig` — tüm alanlar",
))

# ── Modül 5.2 — TLS, Ağ ve Dinleme ────────────────────────────────

LESSONS.append(dict(
    filename="05-02-01-listenconfig-tum-alanlar.md",
    num="5.2.1",
    title="`ListenConfig` — tüm alanlar",
    sure="~50 dk",
    prereq="Modül 5.1; 2.1.7",
    nedir="""**ListenConfig**, Fiber v3'te `app.Listen(addr, cfg)` ile sunucu başlatma ayarlarını taşır. TLS, prefork, startup banner, listener override ve graceful davranış tek struct'ta toplanır.

v2'de dağınık olan `ListenTLS`, `Prefork` config vb. v3'te birleşmiştir.""",
    neden="""Ortam bazlı dağıtım (dev/staging/prod) için tek kaynak:

- TLS dosya yolları vs TLSConfig struct
- EnablePrefork prod Linux'ta
- DisableStartupMessage container log gürültüsünü azaltır
- Listener custom (UNIX socket 5.2.6)""",
    nasil="""### ListenConfig alanları

| Alan | Açıklama |
|------|----------|
| `EnablePrefork` | Çoklu worker process |
| `EnablePrintListener` | Dinleme adresini logla |
| `DisableStartupMessage` | Fiber banner'ı kapat |
| `CertFile`, `CertKeyFile` | PEM dosya yolları (basit TLS) |
| `TLSConfig` | `*tls.Config` — gelişmiş TLS |
| `AutoTLS` | ACME / Let's Encrypt |
| `TLSMinVersion` | Minimum TLS sürümü |
| `Listener` | Özel `net.Listener` |
| `TLSListener` | Özel TLS listener |
| `BeforeListenHook` | Dinlemeden önce callback |
| `AfterListenHook` | Dinleme başladıktan sonra |

```go
cfg := fiber.ListenConfig{
    EnablePrefork:           false,
    DisableStartupMessage:   os.Getenv("ENV") == "prod",
    EnablePrintListener:     true,
    CertFile:                "./certs/server.crt",
    CertKeyFile:             "./certs/server.key",
    BeforeListenHook: func(addr string, cfg fiber.ListenConfig) error {
        log.Printf("dinleniyor: %s", addr)
        return nil
    },
}
app.Listen(":3443", cfg)
```

### Profil örneği

```go
func listenConfig(env string) fiber.ListenConfig {
    switch env {
    case "prod":
        return fiber.ListenConfig{
            EnablePrefork:         true,
            DisableStartupMessage:   true,
            TLSMinVersion:           tls.VersionTLS12,
        }
    default:
        return fiber.ListenConfig{EnablePrintListener: true}
    }
}
```""",
    dene="""1. Her alanı tek tek değiştirerek startup log farkını gözlemle.
2. dev/prod iki profil yaz; hangi alanın neden açık olduğunu tabloya yaz.
3. BeforeListenHook ile cert dosya varlığını doğrula.""",
    hatalar=[
        ("v2 Prefork config kullanmak", "EnablePrefork ListenConfig'te"),
        ("CertFile ve TLSConfig çakışması", "Bir yöntem seç — genelde TLSConfig prod'da"),
        ("Hook'ta blocking işlem", "Hızlı doğrulama; ağır iş startup dışında"),
        ("Relative cert path prod'da", "Mutlak path veya secret mount"),
    ],
    quiz=[
        ("Prefork v3'te hangi alan?", "`EnablePrefork`"),
        ("TLS dosya için hangi alanlar?", "`CertFile` ve `CertKeyFile`"),
        ("BeforeListenHook ne zaman?", "Listener bind öncesi"),
    ],
    odev="dev/staging/prod için üç ListenConfig profili + README tablosu (alan, değer, gerekçe).",
    next_file="05-02-02-tls-manuel-yapilandirma-tlsconfig.md",
    next_title="Ders 5.2.2 — TLS manuel yapılandırma — `TLSConfig`",
))

LESSONS.append(dict(
    filename="05-02-02-tls-manuel-yapilandirma-tlsconfig.md",
    num="5.2.2",
    title="TLS manuel yapılandırma — `TLSConfig`",
    sure="~45 dk",
    prereq="Ders 5.2.1",
    nedir="""**TLSConfig** (`*crypto/tls.Config`), sertifika zinciri, cipher suite, client auth ve ALPN gibi gelişmiş TLS ayarlarını kontrol eder. Fiber v3'te `ListenConfig.TLSConfig` ile verilir.

Basit PEM dosyaları yetmezse (mTLS, custom CA, SNI) TLSConfig şarttır.""",
    neden="""Güvenlik ve uyumluluk:

- Minimum TLS 1.2/1.3 zorunluluğu
- Kurumsal CA zinciri
- mTLS hazırlığı (5.2.5)
- HTTP/2 ALPN (`NextProtos`)""",
    nasil="""### TLSConfig ile dinleme

```go
cert, err := tls.LoadX509KeyPair("server.crt", "server.key")
if err != nil {
    log.Fatal(err)
}

tlsCfg := &tls.Config{
    Certificates: []tls.Certificate{cert},
    MinVersion:   tls.VersionTLS12,
    CurvePreferences: []tls.CurveID{tls.X25519, tls.CurveP256},
}

app := fiber.New()
app.Get("/", func(c fiber.Ctx) error { return c.SendString("secure") })

log.Fatal(app.Listen(":3443", fiber.ListenConfig{
    TLSConfig: tlsCfg,
}))
```

### Cipher ve versiyon

```go
tlsCfg := &tls.Config{
    MinVersion: tls.VersionTLS13,
    // Go 1.22+ varsayılan cipher'lar genelde yeterli
}
```

### Test

```bash
curl -vk https://localhost:3443/
openssl s_client -connect localhost:3443 -tls1_2
```""",
    dene="""1. Self-signed cert üret (`mkcert` veya openssl).
2. TLS 1.1'i MinVersion ile engelle — bağlantı reddedilmeli.
3. `openssl s_client` ile protokol ve cipher çıktısını kaydet.""",
    hatalar=[
        ("CertFile + TLSConfig karışık kullanım", "Tek yol seç"),
        ("MinVersion ayarsız bırakmak", "TLS 1.2+ zorunlu kıl"),
        ("Self-signed cert prod'da", "Gerçek CA veya internal PKI"),
        ("Sertifika süresi izlenmiyor", "Expiry alert kur"),
    ],
    quiz=[
        ("TLSConfig ne sağlar?", "Gelişmiş TLS davranış kontrolü"),
        ("MinVersion neden?", "Eski zayıf protokolleri engellemek"),
        ("LoadX509KeyPair ne yükler?", "PEM cert + private key çifti"),
    ],
    odev="TLS 1.3 zorunlu ListenConfig profili yaz; openssl ile doğrulama adımlarını README'ye ekle.",
    next_file="05-02-03-autotls-acme-lets-encrypt-otomatik-sertifika.md",
    next_title="Ders 5.2.3 — AutoTLS / ACME — Let's Encrypt otomatik sertifika",
))

LESSONS.append(dict(
    filename="05-02-03-autotls-acme-lets-encrypt-otomatik-sertifika.md",
    num="5.2.3",
    title="AutoTLS / ACME — Let's Encrypt otomatik sertifika",
    sure="~50 dk",
    prereq="Ders 5.2.2",
    nedir="""**AutoTLS**, Fiber'ın ACME protokolü (Let's Encrypt vb.) ile otomatik sertifika alıp yenilemesidir. `ListenConfig.AutoTLS` yapılandırması ile etkinleştirilir.

Manuel cert yenileme operasyon yükünü azaltır — domain DNS ve 80/443 erişimi şart.""",
    neden="""Kısa ömürlü Let's Encrypt sertifikaları (90 gün) otomatik yenileme olmadan outage riski taşır. AutoTLS:

- İlk başlatmada cert alır
- Yenileme zamanı gelince otomatik günceller
- Staging ACME ile test edilebilir""",
    nasil="""### Temel AutoTLS

```go
app := fiber.New(fiber.Config{
    TrustedOrigins: []string{"https://api.example.com"},
})

cfg := fiber.ListenConfig{
    AutoTLS: &fiber.AutoTLSConfig{
        Domains: []string{"api.example.com"},
        Email:   "ops@example.com",
        // CacheDir: "./certs/acme", // yenileme cache
    },
}

log.Fatal(app.Listen(":443", cfg))
```

### Gereksinimler

| Gereksinim | Açıklama |
|------------|----------|
| Public DNS | Domain sunucuya çözülmeli |
| Port 80/443 | HTTP-01 veya TLS-ALPN challenge |
| Rate limit | Let's Encrypt staging ile test |

### Staging test

ACME staging endpoint kullan (Fiber/sertifikat sağlayıcı docs) — prod limitine takılma.""",
    dene="""1. Lokalde staging ACME ile deneme (veya mkcert alternatifi dokümante et).
2. Domain olmadan hata mesajını gözlemle.
3. Cert cache dizinini sil-yenile senaryosunu not al.""",
    hatalar=[
        ("Prod limitinde deneme", "Staging ACME kullan"),
        ("DNS propagation beklemeden panic", "TTL ve propagation planla"),
        ("AutoTLS + manuel CertFile karışımı", "Tek strateji seç"),
        ("Renewal failure alert yok", "Cert expiry monitoring"),
    ],
    quiz=[
        ("AutoTLS ne protokol?", "ACME (Let's Encrypt)"),
        ("Domains alanı ne?", "Sertifika alınacak host listesi"),
        ("Neden staging?", "Rate limit ve güvenli test"),
    ],
    odev="AutoTLS config taslağı + deployment checklist (DNS, firewall, staging test).",
    next_file="05-02-04-tls-minimum-versiyon-tlsminversion.md",
    next_title="Ders 5.2.4 — TLS minimum versiyon (`TLSMinVersion`)",
))

LESSONS.append(dict(
    filename="05-02-04-tls-minimum-versiyon-tlsminversion.md",
    num="5.2.4",
    title="TLS minimum versiyon (`TLSMinVersion`)",
    sure="~35 dk",
    prereq="Ders 5.2.3",
    nedir="""**TLSMinVersion**, Fiber `ListenConfig` üzerinden kabul edilen en düşük TLS protokol sürümünü belirler. TLS 1.0/1.1 artık güvensiz kabul edilir; 1.2 minimum, 1.3 tercih edilir.""",
    neden="""Uyumluluk denetimleri (PCI-DSS, kurumsal policy) minimum TLS 1.2 ister. Eski istemci desteği ile güvenlik trade-off'u bilinçli yapılmalı.""",
    nasil="""```go
import "crypto/tls"

app.Listen(":3443", fiber.ListenConfig{
    CertFile:      "server.crt",
    CertKeyFile:   "server.key",
    TLSMinVersion: tls.VersionTLS12,
})

// veya TLSConfig içinde
tlsCfg := &tls.Config{
    MinVersion: tls.VersionTLS13,
}
app.Listen(":3443", fiber.ListenConfig{TLSConfig: tlsCfg})
```

### Doğrulama

```bash
openssl s_client -connect localhost:3443 -tls1_1
# handshake failure beklenir

openssl s_client -connect localhost:3443 -tls1_2
# başarılı
```

| Versiyon | Durum |
|----------|-------|
| TLS 1.0/1.1 | Kullanma |
| TLS 1.2 | Minimum kabul |
| TLS 1.3 | Önerilen |""",
    dene="""1. TLSMinVersion TLS12 ile 1.1 bağlantısını reddet.
2. TLS13'e yükselt; eski openssl client davranışını not al.
3. Compliance checklist'e TLS maddesi ekle.""",
    hatalar=[
        ("MinVersion ayarsız", "Varsayılan yeter sanmak — explicit ayarla"),
        ("TLSMinVersion vs TLSConfig.MinVersion çakışması", "Tek kaynak kullan"),
        ("Legacy client için 1.0 açık bırakmak", "Risk kabul belgesi olmadan yapma"),
        ("Test ortamında prod TLS farkı unutmak", "Parity sağla"),
    ],
    quiz=[
        ("Önerilen minimum TLS?", "TLS 1.2"),
        ("TLSMinVersion nerede?", "fiber.ListenConfig"),
        ("TLS 1.1 neden kapatılır?", "Bilinen zafiyetler, standart dışı"),
    ],
    odev="TLS 1.2 ve 1.3 için ayrı test script'leri (openssl) + pass/fail tablosu.",
    next_file="05-02-05-mutual-tls-mtls.md",
    next_title="Ders 5.2.5 — Mutual TLS (mTLS)",
))

LESSONS.append(dict(
    filename="05-02-05-mutual-tls-mtls.md",
    num="5.2.5",
    title="Mutual TLS (mTLS)",
    sure="~50 dk",
    prereq="Ders 5.2.4",
    nedir="""**mTLS**, hem sunucunun hem istemcinin sertifika sunarak kimlik doğrulamasıdır. `tls.Config.ClientAuth = tls.RequireAndVerifyClientCert` ile istemci cert zorunlu kılınır.

Servis-mesh ve zero-trust mimaride internal API'ler için yaygındır.""",
    neden="""API key yerine cert tabanlı kimlik:

- İstemci spoofing zorlaşır
- Cert rotation PKI ile yönetilir
- B2B entegrasyonlarda kurumsal standart""",
    nasil="""### Sunucu TLSConfig

```go
caCert, _ := os.ReadFile("ca.crt")
caPool := x509.NewCertPool()
caPool.AppendCertsFromPEM(caCert)

serverCert, _ := tls.LoadX509KeyPair("server.crt", "server.key")

tlsCfg := &tls.Config{
    Certificates: []tls.Certificate{serverCert},
    ClientCAs:    caPool,
    ClientAuth:   tls.RequireAndVerifyClientCert,
    MinVersion:   tls.VersionTLS12,
}

app.Listen(":3443", fiber.ListenConfig{TLSConfig: tlsCfg})
```

### İstemci curl

```bash
curl --cert client.crt --key client.key --cacert ca.crt https://localhost:3443/
```

### Fiber client (outbound mTLS)

```go
client := fiber.AcquireClient()
client.SetTLSConfig(&tls.Config{
    Certificates: []tls.Certificate{clientCert},
    RootCAs:      caPool,
})
```""",
    dene="""1. CA + server + client cert zinciri oluştur (openssl veya cfssl).
2. Client cert olmadan istek — reddedilmeli.
3. Geçerli client cert ile başarılı istek.""",
    hatalar=[
        ("ClientAuth VerifyClientCertIfGiven", "RequireAndVerifyClientCert kullan"),
        ("CA pool eksik", "ClientCAs doğru yükle"),
        ("Cert expiry izlenmiyor", "Rotation takvimi"),
        ("Private key repo'da", "Secret manager kullan"),
    ],
    quiz=[
        ("mTLS farkı?", "İstemci de sertifika sunar"),
        ("ClientAuth değeri?", "RequireAndVerifyClientCert"),
        ("ClientCAs ne?", "Güvenilen istemci CA pool'u"),
    ],
    odev="openssl ile 3 cert'li mTLS lab kur; adım adım README + Fiber ListenConfig kodu.",
    next_file="05-02-06-unix-socket-networkunix-unixsocketfilemode.md",
    next_title="Ders 5.2.6 — UNIX socket — `NetworkUnix`, `UnixSocketFileMode`",
))

LESSONS.append(dict(
    filename="05-02-06-unix-socket-networkunix-unixsocketfilemode.md",
    num="5.2.6",
    title="UNIX socket — `NetworkUnix`, `UnixSocketFileMode`",
    sure="~40 dk",
    prereq="Ders 5.2.5",
    nedir="""**UNIX domain socket**, aynı makinede process'ler arası iletişim için TCP'ye alternatif düşük gecikmeli kanaldır. Fiber v3'te `fiber.Config.NetworkUnix` ve `UnixSocketFileMode` ile yapılandırılır.

Nginx → Fiber arasında localhost TCP yerine socket dosyası (`/var/run/app.sock`) kullanılabilir.""",
    neden="""Performans ve güvenlik:

- TCP overhead yok (aynı host)
- Firewall'da port açmadan internal iletişim
- Dosya izinleri ile erişim kontrolü (0660 + grup)""",
    nasil="""### Fiber UNIX socket

```go
const sockPath = "/var/run/myapp.sock"

app := fiber.New(fiber.Config{
    NetworkUnix:         sockPath,
    UnixSocketFileMode:  0660,
})

// Eski socket dosyasını temizle
_ = os.Remove(sockPath)

app.Get("/health", func(c fiber.Ctx) error {
    return c.SendString("ok")
})

log.Fatal(app.Listen("")) // addr boş — NetworkUnix kullanılır
```

### nginx upstream

```nginx
upstream fiber_backend {
    server unix:/var/run/myapp.sock;
}
```

### İzinler

```bash
chown app:nginx /var/run/myapp.sock
chmod 660 /var/run/myapp.sock
```

| Alan | Açıklama |
|------|----------|
| `NetworkUnix` | Socket dosya yolu |
| `UnixSocketFileMode` | os.FileMode (ör. 0660) |""",
    dene="""1. UNIX socket ile Fiber başlat; `curl --unix-socket` ile test et.
2. FileMode 0660 vs 0777 farkını güvenlik açısından not al.
3. nginx reverse proxy config taslağı yaz.""",
    hatalar=[
        ("Eski socket dosyası temizlenmiyor", "Startup'ta os.Remove"),
        ("0777 izin prod'da", "Minimal grup izni"),
        ("Windows'ta UNIX socket beklemek", "Linux/macOS odaklı özellik"),
        ("Listen addr ile karıştırmak", "NetworkUnix set edilince addr boş olabilir"),
    ],
    quiz=[
        ("NetworkUnix ne?", "UNIX domain socket dosya yolu"),
        ("UnixSocketFileMode ne?", "Socket dosyası izin bitleri"),
        ("nginx nasıl bağlanır?", "unix:/path upstream"),
    ],
    odev="Docker + nginx + Fiber UNIX socket minimal compose taslağı (README adımları).",
    next_file="05-02-07-trustedorigins-https-examplecom.md",
    next_title="Ders 5.2.7 — TrustedOrigins — `https://*.example.com`",
))

LESSONS.append(dict(
    filename="05-02-07-trustedorigins-https-examplecom.md",
    num="5.2.7",
    title="TrustedOrigins — `https://*.example.com`",
    sure="~35 dk",
    prereq="Ders 5.2.6",
    nedir="""**TrustedOrigins**, CORS ve CSRF middleware'lerinin güveneceği origin listesidir. `fiber.Config.TrustedOrigins` ile verilir; wildcard destekler (`https://*.example.com`).

Origin = scheme + host + port; tarayıcı güvenlik modelinin temel birimidir.""",
    neden="""Yanlış origin config:

- CSRF koruması bypass veya legit istek reddi
- CORS preflight hataları
- Multi-tenant SaaS'ta tenant izolasyonu""",
    nasil="""```go
app := fiber.New(fiber.Config{
    TrustedOrigins: []string{
        "https://app.example.com",
        "https://*.staging.example.com",
        "http://localhost:5173", // dev only
    },
})

app.Use(cors.New(cors.Config{
    AllowOrigins:     []string{"https://app.example.com"},
    AllowCredentials: true,
}))

app.Use(csrf.New(csrf.Config{
    // TrustedOrigins CSRF token doğrulamasında kullanılır
}))
```

### Wildcard kuralları

| Pattern | Eşleşir |
|---------|---------|
| `https://*.example.com` | `https://api.example.com` |
| `http://localhost:3000` | Tam eşleşme (dev) |

Prod'da `*` ile tüm origin açma — güvenlik riski.""",
    dene="""1. TrustedOrigins dışı origin'den fetch — CORS hatası gözlemle.
2. Wildcard subdomain ekle — eşleşmeyi test et.
3. localhost'u prod config'ten çıkar.""",
    hatalar=[
        ("AllowOrigins: * + credentials", "Tarayıcı reddeder — explicit origin"),
        ("HTTP origin prod'da", "HTTPS zorunlu"),
        ("Wildcard fazla geniş", "*.example.com vs *"),
        ("CSRF + CORS origin uyumsuzluğu", "Aynı listeyi senkron tut"),
    ],
    quiz=[
        ("TrustedOrigins ne için?", "CORS/CSRF origin doğrulama"),
        ("Wildcard örneği?", "`https://*.example.com`"),
        ("Credentials ile * kullanılır mı?", "Hayır"),
    ],
    odev="dev/staging/prod TrustedOrigins matrisi + her ortam için test curl komutları.",
    next_file="05-02-08-proxy-arkasinda-calisma-x-forwarded.md",
    next_title="Ders 5.2.8 — Proxy arkasında çalışma — `X-Forwarded-*`",
))

LESSONS.append(dict(
    filename="05-02-08-proxy-arkasinda-calisma-x-forwarded.md",
    num="5.2.8",
    title="Proxy arkasında çalışma — `X-Forwarded-*`",
    sure="~40 dk",
    prereq="Ders 5.2.7",
    nedir="""Reverse proxy (nginx, Traefik, Cloudflare) arkasında Fiber çalışırken gerçek istemci IP ve protokol `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host` header'larında gelir.

Fiber `EnableTrustedProxyCheck` ve `TrustedProxies` ile bu header'lara güvenilir kaynaklardan mı gelindiğini kontrol eder.""",
    neden="""Proxy olmadan:

- `c.IP()` proxy IP'si döner — rate limit yanlış hedefler
- HTTPS redirect HTTP sanır
- Audit log'lar yanlış istemci kaydeder""",
    nasil="""```go
app := fiber.New(fiber.Config{
    EnableTrustedProxyCheck: true,
    TrustedProxies: []string{
        "127.0.0.1",
        "10.0.0.0/8",
        "::1",
    },
    ProxyHeader: fiber.HeaderXForwardedFor,
})

app.Get("/whoami", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "ip":       c.IP(),
        "protocol": c.Protocol(),
        "hostname": c.Hostname(),
    })
})
```

### nginx header'ları

```nginx
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header Host $host;
```

| Header | Bilgi |
|--------|-------|
| X-Forwarded-For | İstemci IP zinciri |
| X-Forwarded-Proto | http/https |
| X-Forwarded-Host | Orijinal host |""",
    dene="""1. nginx arkasında Fiber çalıştır; `/whoami` ile gerçek IP'yi doğrula.
2. TrustedProxies dışı IP'den spoof header gönder — reddedilmeli.
3. X-Forwarded-Proto ile HTTPS redirect middleware test et.""",
    hatalar=[
        ("TrustedProxies olmadan header'a güvenmek", "Spoof riski — IP allowlist"),
        ("EnableTrustedProxyCheck kapalı prod", "Proxy arkasında aç"),
        ("Çift proxy zinciri unutulması", "X-Forwarded-For parse kuralları"),
        ("Cloudflare IP listesi güncel değil", "Sağlayıcı CIDR güncelle"),
    ],
    quiz=[
        ("c.IP() proxy'de neden yanlış?", "Doğrudan bağlantı proxy'den gelir"),
        ("TrustedProxies ne?", "Güvenilen proxy IP/CIDR listesi"),
        ("X-Forwarded-Proto ne?", "Orijinal şema http/https"),
    ],
    odev="nginx + Fiber docker-compose; spoof header test senaryosu dokümante et.",
    next_file="05-02-09-graceful-shutdown-shutdownwithcontext-timeout.md",
    next_title="Ders 5.2.9 — Graceful shutdown — `ShutdownWithContext`, timeout",
))

LESSONS.append(dict(
    filename="05-02-09-graceful-shutdown-shutdownwithcontext-timeout.md",
    num="5.2.9",
    title="Graceful shutdown — `ShutdownWithContext`, timeout",
    sure="~45 dk",
    prereq="Ders 5.2.8; 4.1.3",
    nedir="""**Graceful shutdown**, yeni istek kabul etmeyi durdurup mevcut isteklerin tamamlanmasını bekleyerek sunucuyu kapatmaktır. Fiber v3 `app.ShutdownWithContext(ctx)` ile context timeout sınırı konur.

SIGTERM (Kubernetes pod eviction) senaryosunda veri kaybını azaltır.""",
    neden="""Ani kill (`SIGKILL`):

- Yarım kalan DB transaction
- WebSocket/SSE bağlantı kopması
- Load balancer hala ölü pod'a trafik yönlendirir""",
    nasil="""```go
package main

import (
    "context"
    "log"
    "os"
    "os/signal"
    "syscall"
    "time"

    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/slow", func(c fiber.Ctx) error {
        time.Sleep(3 * time.Second)
        return c.SendString("done")
    })

    go func() {
        if err := app.Listen(":3000"); err != nil {
            log.Printf("listen: %v", err)
        }
    }()

    quit := make(chan os.Signal, 1)
    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
    <-quit

    log.Println("shutdown başlıyor...")
    ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()

    if err := app.ShutdownWithContext(ctx); err != nil {
        log.Fatalf("shutdown hatası: %v", err)
    }
    log.Println("temiz çıkış")
}
```

### Kubernetes preStop

```yaml
lifecycle:
  preStop:
    exec:
      command: ["sleep", "5"]
```

| Parametre | Öneri |
|-----------|-------|
| Shutdown timeout | En uzun istek + buffer |
| preStop sleep | LB deregistration süresi |""",
    dene="""1. `/slow` isteği atarken SIGINT gönder — istek tamamlanmalı.
2. Timeout'u 1s yap — uzun istek kesilmeli.
3. Kubernetes manifest taslağına preStop ekle.""",
    hatalar=[
        ("ShutdownWithContext timeout yok", "context.WithTimeout kullan"),
        ("Background job graceful değil", "OnShutdown hook ile durdur"),
        ("LB hemen trafik kesmiyor", "preStop + readiness"),
        ("Shutdown sonrası log.Fatal Listen", "Listen hatasını shutdown ile ayır"),
    ],
    quiz=[
        ("ShutdownWithContext ne bekler?", "Mevcut isteklerin bitmesi"),
        ("Timeout aşılırsa?", "context.DeadlineExceeded — zorla kapanış"),
        ("SIGTERM ne zaman?", "K8s pod termination"),
    ],
    odev="Graceful shutdown + 5s slow handler demo; timeout 3s vs 10s davranış raporu.",
    next_file="05-02-10-sendearlyhints-http-103.md",
    next_title="Ders 5.2.10 — SendEarlyHints (HTTP 103)",
))

LESSONS.append(dict(
    filename="05-02-10-sendearlyhints-http-103.md",
    num="5.2.10",
    title="SendEarlyHints (HTTP 103)",
    sure="~35 dk",
    prereq="Ders 5.2.9; 2.4.16",
    nedir="""**HTTP 103 Early Hints**, ana yanıt gelmeden tarayıcıya preload ipuçları gönderir. Fiber v3 `c.SendEarlyHints([]string{...})` ile Link header satırları erken iletir.

HTTP/2 ve destekleyen reverse proxy gerektirir.""",
    neden="""Kritik CSS/JS/font erken keşfi LCP (Largest Contentful Paint) iyileştirebilir. Ağır backend işlemi sırasında tarayıcı boşta beklemek yerine asset indirebilir.""",
    nasil="""```go
app.Get("/dashboard", func(c fiber.Ctx) error {
    if err := c.SendEarlyHints([]string{
        "</static/app.css>; rel=preload; as=style",
        "</static/app.js>; rel=preload; as=script",
        "</static/logo.woff2>; rel=preload; as=font; crossorigin",
    }); err != nil {
        return err
    }

    // Simüle ağır iş
    time.Sleep(400 * time.Millisecond)
    return c.Type("html").SendString(`<!DOCTYPE html><html>...</html>`)
})
```

### Destek kontrolü

- HTTP/2 terminasyon nginx'te
- Destek yoksa Fiber graceful fallback — ana yanıt normal döner

| İpucu | Açıklama |
|-------|----------|
| Sadece HTML route | API JSON'da gereksiz |
| Kritik asset seç | Her dosyayı preload etme |""",
    dene="""1. Static asset'li sayfa + Early Hints aç/kapa waterfall karşılaştırması.
2. HTTP/1.1 only ortamda davranışı not al.
3. Chrome DevTools Network'te 103 satırını bul.""",
    hatalar=[
        ("Her route'ta hints", "Sadece ağır HTML sayfaları"),
        ("Preload listesi şişkin", "LCP-critical subset"),
        ("HTTP/2 desteği kontrol edilmedi", "Proxy config doğrula"),
        ("SendEarlyHints hatası yutuluyor", "error return et"),
    ],
    quiz=[
        ("103 status ne sağlar?", "Erken Link/preload ipuçları"),
        ("SendEarlyHints parametresi?", "Link header satırları slice'ı"),
        ("Ne zaman kullanma?", "Hafif JSON API endpoint'lerinde"),
    ],
    odev="Static asset'li HTML + Early Hints; Lighthouse LCP önce/sonra notları.",
    next_file="05-03-01-yapilandirilmis-loglama-slog-fiber-logger.md",
    next_title="Ders 5.3.1 — Yapılandırılmış loglama — `slog` + Fiber logger",
))

# ── Modül 5.3 — Gözlemlenebilirlik ─────────────────────────────────

LESSONS.append(dict(
    filename="05-03-01-yapilandirilmis-loglama-slog-fiber-logger.md",
    num="5.3.1",
    title="Yapılandırılmış loglama — `slog` + Fiber logger",
    sure="~40 dk",
    prereq="Modül 5.2; 1.7.11",
    nedir="""**slog** (Go 1.21+), yapılandırılmış loglama standardıdır — key-value alanları JSON veya text olarak çıkar. Fiber `middleware/logger` veya custom middleware ile `slog` entegre edilir.

Düz `log.Println` yerine makine tarafından parse edilebilir log üretirsin.""",
    neden="""Prod gözlemlenebilirlik:

- ELK/Loki/Grafana'da filtreleme (`level=error`, `user_id=42`)
- Log aggregation ve alert
- Fiber istek metadata'sı (method, path, status, latency) tek satırda""",
    nasil="""### slog + Fiber middleware

```go
package main

import (
    "log/slog"
    "os"
    "time"

    "github.com/gofiber/fiber/v3"
)

func SlogMiddleware(log *slog.Logger) fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        log.Info("request",
            slog.String("method", c.Method()),
            slog.String("path", c.Path()),
            slog.Int("status", c.Response().StatusCode()),
            slog.Duration("latency", time.Since(start)),
            slog.String("ip", c.IP()),
        )
        return err
    }
}

func main() {
    log := slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
        Level: slog.LevelInfo,
    }))

    app := fiber.New()
    app.Use(SlogMiddleware(log))
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("ok")
    })
    log.Info("server starting", slog.String("addr", ":3000"))
    _ = app.Listen(":3000")
}
```

### Fiber built-in logger (3.2.1)

```go
import "github.com/gofiber/fiber/v3/middleware/logger"

app.Use(logger.New(logger.Config{
    Format: "${time} ${status} ${latency} ${method} ${path}\\n",
}))
```

| Yaklaşım | Ne zaman |
|----------|----------|
| slog custom | Tam JSON kontrolü |
| Fiber logger | Hızlı başlangıç |""",
    dene="""1. JSON slog middleware ile 10 istek at; jq ile filtrele.
2. Log level Debug'a al — gürültüyü gözlemle.
3. Error handler'da slog.Error ile stack/context ekle.""",
    hatalar=[
        ("PII loglama", "Email/TC maskele veya çıkar"),
        ("Senkron disk I/O her istekte", "Async handler veya sampling"),
        ("Log format tutarsız", "Tek schema — JSON standard"),
        ("slog + fmt.Println karışık", "Tek logger instance"),
    ],
    quiz=[
        ("slog avantajı?", "Yapılandırılmış key-value log"),
        ("JSONHandler ne üretir?", "Satır başına JSON obje"),
        ("Latency nasıl loglanır?", "time.Since(start) + slog.Duration"),
    ],
    odev="slog JSON middleware + error alanları; örnek log satırını README'ye yapıştır.",
    next_file="05-03-02-log-seviyeleri-ve-correlation-id.md",
    next_title="Ders 5.3.2 — Log seviyeleri ve correlation ID",
))

LESSONS.append(dict(
    filename="05-03-02-log-seviyeleri-ve-correlation-id.md",
    num="5.3.2",
    title="Log seviyeleri ve correlation ID",
    sure="~40 dk",
    prereq="Ders 5.3.1; 3.2.3",
    nedir="""**Log seviyeleri** (Debug, Info, Warn, Error) gürültüyü filtreler. **Correlation ID** (request ID), dağıtık sistemde tek isteği uçtan uca izlemek için tüm servis loglarında aynı ID taşınır.

Fiber `middleware/requestid` correlation ID üretir veya gelen header'ı kullanır.""",
    neden="""Incident response:

- "Bu kullanıcının isteği hangi microservice'te fail etti?"
- Prod'da Debug kapalı — maliyet ve gürültü
- Support ticket → correlation ID ile log arama""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3/middleware/requestid"
)

app.Use(requestid.New(requestid.Config{
    Header: "X-Request-ID",
}))

app.Use(func(c fiber.Ctx) error {
    reqID := requestid.FromContext(c)
    slog.Info("incoming",
        slog.String("request_id", reqID),
        slog.String("path", c.Path()),
    )
    err := c.Next()
    if err != nil {
        slog.Error("handler error",
            slog.String("request_id", reqID),
            slog.Any("error", err),
        )
    }
    return err
})

// Downstream çağrıda header ilet
client.SetHeader("X-Request-ID", requestid.FromContext(c))
```

### Seviye yönetimi

```go
level := slog.LevelInfo
if os.Getenv("DEBUG") == "1" {
    level = slog.LevelDebug
}
handler := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: level})
```

| Seviye | Kullanım |
|--------|----------|
| Debug | Geliştirme detayı |
| Info | Normal akış |
| Warn | Anormal ama devam |
| Error | Hata, müdahale gerek |""",
    dene="""1. X-Request-ID gönder — aynı ID'nin logda göründüğünü doğrula.
2. Üretilen ID'yi downstream mock'a ilet.
3. DEBUG=1 ile seviye farkını gözlemle.""",
    hatalar=[
        ("Request ID her logda yok", "Middleware'de context'e ekle"),
        ("UUID üretip header set etmemek", "Response'a da X-Request-ID dön"),
        ("Prod'da Debug açık", "Env ile kontrol"),
        ("Downstream'e ID iletilmiyor", "Outbound header zorunlu"),
    ],
    quiz=[
        ("Correlation ID amacı?", "Tek isteği tüm servislerde izlemek"),
        ("requestid middleware ne?", "ID üretir veya header'dan alır"),
        ("Error logda ne olmalı?", "request_id + error detayı"),
    ],
    odev="2 servisli mock: API → worker; X-Request-ID zincirini log örnekleriyle göster.",
    next_file="05-03-03-opentelemetry-trace-metric-log.md",
    next_title="Ders 5.3.3 — OpenTelemetry — trace, metric, log",
))

LESSONS.append(dict(
    filename="05-03-03-opentelemetry-trace-metric-log.md",
    num="5.3.3",
    title="OpenTelemetry — trace, metric, log",
    sure="~55 dk",
    prereq="Ders 5.3.2",
    nedir="""**OpenTelemetry (OTel)**, trace, metric ve log için vendor-neutral observability standardıdır. Go SDK + Fiber middleware ile span, counter ve histogram export edilir (Jaeger, OTLP collector vb.).

Üç sütun: **trace** (istek yolu), **metric** (sayısal KPI), **log** (olay detayı).""",
    neden="""Tek vendor lock-in olmadan:

- gRPC/HTTP downstream span propagation
- RED metrikleri (Rate, Errors, Duration)
- SLO dashboard ve alert""",
    nasil="""### Temel OTel kurulum

```bash
go get go.opentelemetry.io/otel
go get go.opentelemetry.io/contrib/instrumentation/github.com/gofiber/fiber/otelfiber/v2
```

```go
import (
    "go.opentelemetry.io/otel"
    "go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracegrpc"
    sdktrace "go.opentelemetry.io/otel/sdk/trace"
    otelfiber "go.opentelemetry.io/contrib/instrumentation/github.com/gofiber/fiber/otelfiber/v2"
)

func initTracer(ctx context.Context) (*sdktrace.TracerProvider, error) {
    exp, err := otlptracegrpc.New(ctx)
    if err != nil {
        return nil, err
    }
    tp := sdktrace.NewTracerProvider(
        sdktrace.WithBatcher(exp),
    )
    otel.SetTracerProvider(tp)
    return tp, nil
}

func main() {
    ctx := context.Background()
    tp, _ := initTracer(ctx)
    defer tp.Shutdown(ctx)

    app := fiber.New()
    app.Use(otelfiber.Middleware())
    app.Get("/users/:id", func(c fiber.Ctx) error {
        _, span := otel.Tracer("api").Start(c.Context(), "fetchUser")
        defer span.End()
        return c.JSON(fiber.Map{"id": c.Params("id")})
    })
    _ = app.Listen(":3000")
}
```

| Sinyal | Örnek |
|--------|-------|
| Trace | HTTP span + custom span |
| Metric | request_duration histogram |
| Log | trace_id ile slog birleşimi |""",
    dene="""1. Jaeger veya OTLP collector docker ile başlat.
2. otelfiber middleware ile istek at — trace UI'da gör.
3. Custom span ekle; parent-child ilişkisini doğrula.""",
    hatalar=[
        ("TracerProvider shutdown unutma", "defer tp.Shutdown"),
        ("Span context downstream iletilmiyor", "W3C traceparent header"),
        ("Her satırda span — cardinality patlaması", "Anlamlı operasyonlara span"),
        ("Collector URL yanlış", "OTEL_EXPORTER_OTLP_ENDPOINT"),
    ],
    quiz=[
        ("OTel üç sütun?", "Trace, metric, log"),
        ("otelfiber ne yapar?", "HTTP istekleri için otomatik span"),
        ("OTLP ne?", "OpenTelemetry export protokolü"),
    ],
    odev="OTel + Jaeger minimal demo; ekran görüntüsü veya trace ID örneği README'de.",
    next_file="05-03-04-prometheus-metrik-endpointi.md",
    next_title="Ders 5.3.4 — Prometheus metrik endpoint'i",
))

LESSONS.append(dict(
    filename="05-03-04-prometheus-metrik-endpointi.md",
    num="5.3.4",
    title="Prometheus metrik endpoint'i",
    sure="~45 dk",
    prereq="Ders 5.3.3",
    nedir="""**Prometheus**, pull tabanlı metrik toplama sistemidir. Fiber uygulaması `/metrics` endpoint'inde Prometheus text formatında counter, gauge ve histogram sunar.

`prometheus/client_golang` + custom middleware ile HTTP metrikleri export edilir.""",
    neden="""Alerting ve kapasite:

- `http_requests_total`, `http_request_duration_seconds`
- Error rate spike alert
- Grafana dashboard veri kaynağı (5.3.5)""",
    nasil="""```go
import (
    "github.com/prometheus/client_golang/prometheus"
    "github.com/prometheus/client_golang/prometheus/promauto"
    "github.com/prometheus/client_golang/prometheus/promhttp"
    "github.com/gofiber/adaptor/v2"
)

var (
    reqTotal = promauto.NewCounterVec(
        prometheus.CounterOpts{Name: "http_requests_total", Help: "Toplam HTTP istek"},
        []string{"method", "path", "status"},
    )
    reqDuration = promauto.NewHistogramVec(
        prometheus.HistogramOpts{Name: "http_request_duration_seconds", Help: "İstek süresi"},
        []string{"method", "path"},
    )
)

func MetricsMiddleware() fiber.Handler {
    return func(c fiber.Ctx) error {
        start := time.Now()
        err := c.Next()
        status := fmt.Sprintf("%d", c.Response().StatusCode())
        path := c.Route().Path // cardinality için route pattern
        reqTotal.WithLabelValues(c.Method(), path, status).Inc()
        reqDuration.WithLabelValues(c.Method(), path).Observe(time.Since(start).Seconds())
        return err
    }
}

app.Use(MetricsMiddleware())
app.Get("/metrics", adaptor.HTTPHandler(promhttp.Handler()))
```

### Cardinality uyarısı

`/users/1`, `/users/2` ayrı label **yapma** — `c.Route().Path` kullan.""",
    dene="""1. `/metrics` scrape et — counter artışını gör.
2. 100 istek sonrası `http_requests_total` değerini kontrol et.
3. Yanlışlıkla raw path label ile cardinality patlat — neden tehlikeli yaz.""",
    hatalar=[
        ("Yüksek cardinality label", "Route pattern veya sınırlı enum"),
        ("/metrics public", "Internal network veya auth"),
        ("Histogram bucket ayarsız", "SLO latency'e göre bucket seç"),
        ("promhttp adaptör unutma", "adaptor.HTTPHandler kullan"),
    ],
    quiz=[
        ("Prometheus pull ne demek?", "Prometheus sunucusu /metrics'i scrape eder"),
        ("Counter vs Gauge?", "Counter artar; gauge anlık değer"),
        ("Neden route pattern label?", "Cardinality kontrolü"),
    ],
    odev="Prometheus middleware + örnek scrape çıktısı; 3 metrik açıklaması README'de.",
    next_file="05-03-05-grafana-dashboard-temel.md",
    next_title="Ders 5.3.5 — Grafana dashboard (temel)",
))

LESSONS.append(dict(
    filename="05-03-05-grafana-dashboard-temel.md",
    num="5.3.5",
    title="Grafana dashboard (temel)",
    sure="~50 dk",
    prereq="Ders 5.3.4",
    nedir="""**Grafana**, Prometheus (ve diğer kaynaklar) verisini görselleştiren dashboard aracıdır. Panel, query (PromQL) ve alert rule tanımlarsın.

Fiber API health: RPS, p95 latency, error rate tek ekranda.""",
    neden="""Sayılar `/metrics` text'inde ham durur — Grafana:

- Trend ve anomaly görsel tespit
- On-call dashboard
- SLO burn rate paneli""",
    nasil="""### docker-compose snippet

```yaml
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
```

`prometheus.yml`:

```yaml
scrape_configs:
  - job_name: fiber
    static_configs:
      - targets: ["host.docker.internal:3000"]
    metrics_path: /metrics
```

### Örnek PromQL panelleri

| Panel | Query |
|-------|-------|
| RPS | `rate(http_requests_total[1m])` |
| p95 latency | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))` |
| Error % | `sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))` |

Grafana UI: Data source → Prometheus → Dashboard → Panel ekle.""",
    dene="""1. Prometheus + Grafana docker ile ayağa kaldır.
2. RPS ve p95 paneli oluştur.
3. Load test (5.1.9) sırasında dashboard'u izle.""",
    hatalar=[
        ("Scrape target yanlış", "host.docker.internal / network"),
        ("PromQL rate window çok kısa", "[1m] veya [5m] tutarlı kullan"),
        ("Dashboard paylaşılmıyor", "JSON export veya IaC"),
        ("Alert threshold keyfi", "SLO tabanlı eşik"),
    ],
    quiz=[
        ("Grafana veri kaynağı?", "Prometheus (bu derste)"),
        ("rate() ne yapar?", "Counter'ın saniye başına artış hızı"),
        ("histogram_quantile ne?", "Yüzdelik latency (p95 vb.)"),
    ],
    odev="3 panelli Grafana dashboard JSON export + kısa kullanım kılavuzu.",
    next_file="05-03-06-dagitik-izleme-distributed-tracing.md",
    next_title="Ders 5.3.6 — Dağıtık izleme (distributed tracing)",
))

LESSONS.append(dict(
    filename="05-03-06-dagitik-izleme-distributed-tracing.md",
    num="5.3.6",
    title="Dağıtık izleme (distributed tracing)",
    sure="~50 dk",
    prereq="Ders 5.3.5",
    nedir="""**Distributed tracing**, microservice zincirinde tek isteğin tüm hop'larını (API → auth → DB → queue) trace ID ile birleştirir. OTel trace context (`traceparent`) servisler arası propagate edilir.

Waterfall görünüm: hangi servis ne kadar sürdü, nerede hata oluştu.""",
    neden="""Monolith log yeterli değil:

- 5 servisli checkout flow'da p99 şişmesi — hangi hop?
- Async worker span parent'a bağlanmalı
- Incident'te MTTR (Mean Time To Repair) kısalır""",
    nasil="""### İki servisli trace

**API (Fiber):**

```go
app.Use(otelfiber.Middleware())

app.Get("/order/:id", func(c fiber.Ctx) error {
    ctx := c.Context()
    client := fiber.AcquireClient()
    defer fiber.ReleaseClient(client)
    // trace context otomatik header'a enjekte edilir (OTel propagator)
    status, body, err := client.GetContext(ctx, "http://inventory:8080/stock/"+c.Params("id"))
    if err != nil {
        return err
    }
    c.Status(status)
    return c.Send(body)
})
```

**Inventory servisi:** Aynı otelfiber — parent span otomatik bağlanır.

### Context propagation

```go
otel.SetTextMapPropagator(propagation.TraceContext{})
```

| Bileşen | Rol |
|---------|-----|
| trace_id | Tüm span'ları birleştirir |
| span_id | Tek operasyon |
| parent span | Çağıran operasyon |""",
    dene="""1. API + inventory iki container; Jaeger'da waterfall gör.
2. Inventory'yi yavaşlat — bottleneck panelinde gör.
3. Log satırına trace_id ekle (slog + OTel bridge).""",
    hatalar=[
        ("Context downstream iletilmiyor", "GetContext(ctx, ...) kullan"),
        ("Propagator set edilmedi", "TraceContext propagator"),
        ("Async job parent span kopuk", "Span link veya context inject"),
        ("Sampling %100 prod", "Head-based sampling düşün"),
    ],
    quiz=[
        ("trace_id ne?", "Dağıtık istek zinciri kimliği"),
        ("traceparent header?", "W3C trace context taşıyıcısı"),
        ("Waterfall ne gösterir?", "Span süreleri zaman çizelgesinde"),
    ],
    odev="2 servis + Jaeger waterfall ekranı; en yavaş span analizi (5 cümle).",
    next_file="05-03-07-sentry-ile-hata-raporlama.md",
    next_title="Ders 5.3.7 — Sentry ile hata raporlama",
))

LESSONS.append(dict(
    filename="05-03-07-sentry-ile-hata-raporlama.md",
    num="5.3.7",
    title="Sentry ile hata raporlama",
    sure="~45 dk",
    prereq="Ders 5.3.6",
    nedir="""**Sentry**, runtime hatalarını (panic, unhandled error) merkezi dashboard'da toplar — stack trace, release, kullanıcı context ve breadcrumb ile. Go SDK + Fiber recover middleware entegrasyonu yaygındır.""",
    neden="""Log her hatayı yakalamaz:

- Panic stack'i otomatik gruplama
- Release regression (v1.2.3'te yeni hata)
- Alert → Slack/PagerDuty""",
    nasil="""```bash
go get github.com/getsentry/sentry-go
```

```go
import (
    "github.com/getsentry/sentry-go"
    sentryfiber "github.com/getsentry/sentry-go/fiber"
)

func main() {
    _ = sentry.Init(sentry.ClientOptions{
        Dsn:              os.Getenv("SENTRY_DSN"),
        Environment:      os.Getenv("ENV"),
        TracesSampleRate: 0.2,
    })
    defer sentry.Flush(2 * time.Second)

    app := fiber.New()
    app.Use(sentryfiber.New(sentryfiber.Options{}))

    app.Get("/panic", func(c fiber.Ctx) error {
        panic("kasıtlı panic test")
    })

    app.Get("/error", func(c fiber.Ctx) error {
        return fiber.NewError(500, "iş hatası")
    })

    _ = app.Listen(":3000")
}
```

### Context zenginleştirme

```go
sentry.ConfigureScope(func(scope *sentry.Scope) {
    scope.SetTag("request_id", requestid.FromContext(c))
    scope.SetUser(sentry.User{ID: userID})
})
```""",
    dene="""1. Sentry dev projesi + DSN ile panic endpoint test et.
2. Dashboard'da issue grubunu incele.
3. request_id tag ekle — log ile çapraz ara.""",
    hatalar=[
        ("DSN repo'da", "Env variable kullan"),
        ("Sample rate %100 yüksek trafik", "TracesSampleRate ayarla"),
        ("PII Sentry'ye", "BeforeSend hook ile filtrele"),
        ("Recover middleware yok", "sentryfiber veya recover + Capture"),
    ],
    quiz=[
        ("Sentry ne toplar?", "Panic ve unhandled error + context"),
        ("DSN ne?", "Proje ingest URL + key"),
        ("TracesSampleRate?", "Performance trace örnekleme oranı"),
    ],
    odev="Sentry entegrasyonu + BeforeSend PII maskeleme örneği kodu.",
    next_file="05-03-08-go-126-goroutine-leak-profili.md",
    next_title="Ders 5.3.8 — Go 1.26 goroutine leak profili",
))

LESSONS.append(dict(
    filename="05-03-08-go-126-goroutine-leak-profili.md",
    num="5.3.8",
    title="Go 1.26 goroutine leak profili",
    sure="~45 dk",
    prereq="Ders 5.3.7; 1.8.11",
    nedir="""**Goroutine leak**, bitmeyen veya bloklanmış goroutine'lerin zamanla birikmesidir. Go 1.26 ile pprof goroutine profili ve runtime trace iyileştirmeleri leak tespitini kolaylaştırır.

Fiber SSE/WebSocket/job handler'larında unutulan goroutine sık leak kaynağıdır.""",
    neden="""Leak belirtileri:

- Memory yavaş artış
- `runtime.NumGoroutine()` sürekli yükselir
- OOM kill — prod outage""",
    nasil="""### Leak simülasyonu (eğitim)

```go
var leakCh = make(chan struct{})

app.Get("/leak", func(c fiber.Ctx) error {
    go func() {
        <-leakCh // sonsuza blok — KASITLI anti-pattern
    }()
    return c.SendStatus(204)
})

app.Get("/debug/goroutines", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "count": runtime.NumGoroutine(),
    })
})
```

### pprof goroutine profili

```bash
go tool pprof http://localhost:3000/debug/pprof/goroutine
# (pprof middleware 5.1.2 gerekli)
(pprof) top
(pprof) traces
```

### Go 1.26 trace

```bash
curl -o trace.out "http://localhost:6060/debug/pprof/trace?seconds=10"
go tool trace trace.out
```

| Araç | Soru |
|------|------|
| NumGoroutine | Anlık sayı trendi |
| pprof goroutine | Stack nerede bloklu |
| trace | Scheduler olayları |""",
    dene="""1. `/leak`'e 100 istek — goroutine sayısı artmalı.
2. pprof goroutine ile stack bul.
3. Düzelt: context cancel veya channel kapat.""",
    hatalar=[
        ("Goroutine spawn without exit path", "context.Done() dinle"),
        ("Leak test kodu prod'da", "Sadece dev profil"),
        ("Sadece heap bakmak", "Goroutine profili ayrı"),
        ("Shutdown'da worker durmuyor", "Graceful job cancel (5.5.3)"),
    ],
    quiz=[
        ("Goroutine leak belirtisi?", "NumGoroutine sürekli artış"),
        ("pprof goroutine ne?", "Bloklu goroutine stack'leri"),
        ("SSE/WebSocket riski?", "Uzun ömürlü conn goroutine'leri"),
    ],
    odev="Kasıtlı leak + fix PR; önce/sonra goroutine count grafiği (metin tablo yeterli).",
    next_file="05-04-01-sse-server-sent-events-tek-yonlu-akis.md",
    next_title="Ders 5.4.1 — SSE (Server-Sent Events) — tek yönlü akış",
))

# ── Modül 5.4 — Gerçek Zamanlı İletişim ───────────────────────────

LESSONS.append(dict(
    filename="05-04-01-sse-server-sent-events-tek-yonlu-akis.md",
    num="5.4.1",
    title="SSE (Server-Sent Events) — tek yönlü akış",
    sure="~40 dk",
    prereq="Modül 5.3",
    nedir="""**SSE**, sunucudan istemciye tek yönlü HTTP stream'dir. `Content-Type: text/event-stream` ve `data: ...\\n\\n` formatı. Tarayıcı `EventSource` API ile dinler.

WebSocket'ten farkı: sadece server→client; daha basit, HTTP proxy uyumlu.""",
    neden="""Canlı bildirim, borsa fiyatı, log tail:

- WebSocket kadar ağır değil
- Otomatik reconnect (EventSource)
- Fiber'de handler uzun süre açık kalır""",
    nasil="""```go
app.Get("/events", func(c fiber.Ctx) error {
    c.Set("Content-Type", "text/event-stream")
    c.Set("Cache-Control", "no-cache")
    c.Set("Connection", "keep-alive")

    c.Context().SetBodyStreamWriter(func(w *bufio.Writer) {
        ticker := time.NewTicker(2 * time.Second)
        defer ticker.Stop()
        for i := 0; i < 10; i++ {
            select {
            case <-c.Context().Done():
                return
            case t := <-ticker.C:
                fmt.Fprintf(w, "data: %s\\n\\n", t.Format(time.RFC3339))
                w.Flush()
            }
        }
    })
    return nil
})
```

### İstemci (JS)

```javascript
const es = new EventSource("/events");
es.onmessage = (e) => console.log(e.data);
```

| SSE | WebSocket |
|-----|-----------|
| Tek yön | Çift yön |
| HTTP | Upgrade protokol |
| EventSource | WebSocket API |""",
    dene="""1. curl -N `/events` ile stream gör.
2. Tarayıcı EventSource ile 10 event al.
3. Client disconnect — goroutine temiz kapanıyor mu kontrol et.""",
    hatalar=[
        ("Flush unutma", "Her event sonrası Flush"),
        ("Context cancel yok", "c.Context().Done() ile çık"),
        ("Proxy buffering", "X-Accel-Buffering: no (nginx)"),
        ("SSE'ye client mesaj göndermeye çalışmak", "WebSocket veya POST kullan"),
    ],
    quiz=[
        ("SSE content-type?", "text/event-stream"),
        ("Veri satır formatı?", "data: ...\\n\\n"),
        ("Ne zaman WebSocket?", "Çift yönlü gerekince"),
    ],
    odev="SSE ticker + EventSource HTML sayfası; disconnect cleanup doğrula.",
    next_file="05-04-02-websocket-cift-yonlu-iletisim.md",
    next_title="Ders 5.4.2 — WebSocket — çift yönlü iletişim",
))

LESSONS.append(dict(
    filename="05-04-02-websocket-cift-yonlu-iletisim.md",
    num="5.4.2",
    title="WebSocket — çift yönlü iletişim",
    sure="~45 dk",
    prereq="Ders 5.4.1",
    nedir="""**WebSocket**, tek TCP bağlantı üzerinde çift yönlü frame iletişimi sağlar. Fiber'de `github.com/gofiber/contrib/v3/websocket` paketi kullanılır.

Chat, oyun, collaborative edit gibi düşük gecikmeli çift yönlü senaryolar.""",
    neden="""SSE yetmez:

- İstemci sunucuya sık mesaj (typing indicator)
- Binary frame (oyun state)
- Subprotocol müzakereesi""",
    nasil="""```bash
go get github.com/gofiber/contrib/v3/websocket
```

```go
import "github.com/gofiber/contrib/v3/websocket"

app.Use("/ws", func(c fiber.Ctx) error {
    if websocket.IsWebSocketUpgrade(c) {
        return c.Next()
    }
    return fiber.ErrUpgradeRequired
})

app.Get("/ws", websocket.New(func(conn *websocket.Conn) {
    defer conn.Close()
    for {
        mt, msg, err := conn.ReadMessage()
        if err != nil {
            break
        }
        log.Printf("recv: %s", msg)
        if err := conn.WriteMessage(mt, append([]byte("echo: "), msg...)); err != nil {
            break
        }
    }
}))
```

### Test

```javascript
const ws = new WebSocket("ws://localhost:3000/ws");
ws.onopen = () => ws.send("merhaba");
ws.onmessage = (e) => console.log(e.data);
```""",
    dene="""1. wscat veya tarayıcı ile echo test.
2. 10 eşzamanlı bağlantı — goroutine/memory izle.
3. IsWebSocketUpgrade olmadan bağlan — 426 bekle.""",
    hatalar=[
        ("Upgrade middleware eksik", "IsWebSocketUpgrade kontrolü"),
        ("ReadMessage loop'ta blocking forever", "Ping/pong timeout ayarla"),
        ("Global conn map race", "sync.Map veya channel hub"),
        ("Prefork + sticky session", "LB cookie/ip hash"),
    ],
    quiz=[
        ("WebSocket upgrade ne?", "HTTP'den WS protokolüne geçiş"),
        ("IsWebSocketUpgrade neden?", "Geçersiz istekleri reddet"),
        ("SSE vs WS yön?", "SSE tek; WS çift yön"),
    ],
    odev="Echo WebSocket servisi + basit HTML client; 5 mesajlı test logu.",
    next_file="05-04-03-socketio-event-based-iletisim.md",
    next_title="Ders 5.4.3 — Socket.io — event-based iletişim",
))

LESSONS.append(dict(
    filename="05-04-03-socketio-event-based-iletisim.md",
    num="5.4.3",
    title="Socket.io — event-based iletişim",
    sure="~45 dk",
    prereq="Ders 5.4.2",
    nedir="""**Socket.io**, event adı + payload modeli üzerine kurulu gerçek zamanlı iletişim katmanıdır. Saf WebSocket yerine `emit/on` semantiği, odalar (rooms) ve fallback transport sunar.

Go tarafında `github.com/googollee/go-socket.io` veya Fiber adapter ile entegre edilir.""",
    neden="""Event modeli okunabilirlik:

- `chat:message`, `user:join` gibi isimli olaylar
- Room broadcast (kanal bazlı)
- JS ekosistemi ile uyum (socket.io-client)""",
    nasil="""### Fiber + socket.io (konsept)

```go
import socketio "github.com/googollee/go-socket.io/v2"

server := socketio.NewServer(nil)

server.OnConnect("/", func(s socketio.Conn) error {
    s.SetContext("")
    log.Println("connected:", s.ID())
    return nil
})

server.OnEvent("/", "chat", func(s socketio.Conn, msg string) {
    server.BroadcastToRoom("/", "lobby", "chat", msg)
})

server.OnEvent("/", "join", func(s socketio.Conn, room string) {
    s.Join(room)
})

app.Get("/socket.io/*", adaptor.HTTPHandler(server))
app.Post("/socket.io/*", adaptor.HTTPHandler(server))
go server.Serve()
defer server.Close()
```

### İstemci

```javascript
import { io } from "socket.io-client";
const socket = io("http://localhost:3000");
socket.emit("join", "lobby");
socket.on("chat", (msg) => console.log(msg));
socket.emit("chat", "Merhaba oda!");
```""",
    dene="""1. Connect + join + chat event akışını test et.
2. İki tarayıcı sekmesi aynı room — broadcast gör.
3. Raw WebSocket ile farkı not al (protokol katmanı).""",
    hatalar=[
        ("HTTP handler GET/POST eksik", "socket.io polling + ws path"),
        ("Room join unutma", "Broadcast boşa gider"),
        ("Event isim typo", "Contract dokümante et"),
        ("go-socket.io sürüm uyumsuzluğu", "client-server major uyumu"),
    ],
    quiz=[
        ("Socket.io emit ne?", "İsimli event + payload gönder"),
        ("Room ne?", "Broadcast grubu"),
        ("Saf WS'den fark?", "Event API + fallback transport"),
    ],
    odev="lobby room + chat event minimal sunucu; 2 client senaryosu README'de.",
    next_file="05-04-04-chat-uygulamasi-ornegi.md",
    next_title="Ders 5.4.4 — Chat uygulaması örneği",
))

LESSONS.append(dict(
    filename="05-04-04-chat-uygulamasi-ornegi.md",
    num="5.4.4",
    title="Chat uygulaması örneği",
    sure="~60 dk",
    prereq="Ders 5.4.3",
    nedir="""Bu derste WebSocket tabanlı **oda (room) chat** uygulaması kuruyoruz: bağlantı hub'ı, kullanıcı adı, mesaj broadcast ve ayrılma olayları. Fiber v3 + websocket contrib.""",
    neden="""Parçaları birleştirme pratiği:

- Hub pattern (register/unregister/broadcast)
- Concurrent connection yönetimi
- Graceful shutdown'da bağlantı kapatma""",
    nasil="""### Hub pattern

```go
type Client struct {
    conn *websocket.Conn
    send chan []byte
}

type Hub struct {
    clients    map[*Client]bool
    broadcast  chan []byte
    register   chan *Client
    unregister chan *Client
}

func (h *Hub) run() {
    for {
        select {
        case c := <-h.register:
            h.clients[c] = true
        case c := <-h.unregister:
            if _, ok := h.clients[c]; ok {
                delete(h.clients, c)
                close(c.send)
            }
        case msg := <-h.broadcast:
            for c := range h.clients {
                select {
                case c.send <- msg:
                default:
                    close(c.send)
                    delete(h.clients, c)
                }
            }
        }
    }
}
```

### Fiber route

```go
hub := &Hub{
    clients: make(map[*Client]bool),
    broadcast: make(chan []byte, 256),
    register: make(chan *Client),
    unregister: make(chan *Client),
}
go hub.run()

app.Get("/ws/chat", websocket.New(func(conn *websocket.Conn) {
    client := &Client{conn: conn, send: make(chan []byte, 256)}
    hub.register <- client
    defer func() { hub.unregister <- client }()
    go client.writePump()
    client.readPump(hub)
}))
```

Mesaj JSON: `{"user":"Ayşe","text":"selam"}`.""",
    dene="""1. 3 tarayıcı sekmesi — mesajlar herkese gitsin.
2. Bir sekme kapat — hub cleanup leak kontrolü.
3. Load test: 50 bağlantı goroutine sayısı.""",
    hatalar=[
        ("Hub goroutine tek — blocking", "select loop ayrı goroutine"),
        ("send channel buffer 0", "Deadlock riski — buffer ekle"),
        ("Broadcast'te mutex yok map race", "Hub tek goroutine'de map yönet"),
        ("Shutdown hub'a sinyal yok", "Context ile hub durdur"),
    ],
    quiz=[
        ("Hub ne yapar?", "Client register/broadcast merkezi"),
        ("Neden ayrı read/write pump?", "Blocking read diğer client'ları bloke etmesin"),
        ("unregister neden?", "Leak ve kapalı conn'a yazmayı önler"),
    ],
    odev="Tam chat demo: HTML UI + hub + kullanıcı adı; graceful shutdown ekle.",
    next_file="05-04-05-bildirim-sistemi-ornegi.md",
    next_title="Ders 5.4.5 — Bildirim sistemi örneği",
))

LESSONS.append(dict(
    filename="05-04-05-bildirim-sistemi-ornegi.md",
    num="5.4.5",
    title="Bildirim sistemi örneği",
    sure="~50 dk",
    prereq="Ders 5.4.4",
    nedir="""**Bildirim sistemi**, olay tetikleyiciler (sipariş hazır, mesaj geldi) ile istemciye anlık iletimi birleştirir. SSE (feed) veya WebSocket (kişisel push) + REST (geçmiş) hibrit mimari yaygındır.""",
    neden="""Ürün ihtiyacı:

- Mobil/web push benzeri UX
- Okunmamış sayacı
- Offline kullanıcıya queue (5.5.5)""",
    nasil="""### Mimari

```
POST /orders → iş kuralı → notification bus → SSE/WS → istemci
GET  /notifications → REST geçmiş
GET  /notifications/stream → SSE canlı
```

```go
type Notification struct {
    ID      string    `json:"id"`
    UserID  string    `json:"user_id"`
    Title   string    `json:"title"`
    Read    bool      `json:"read"`
    Created time.Time `json:"created"`
}

var subscribers = sync.Map{} // userID -> chan Notification

app.Post("/notify/:userID", func(c fiber.Ctx) error {
    n := Notification{
        ID: uuid.NewString(), UserID: c.Params("userID"),
        Title: "Siparişiniz yola çıktı", Created: time.Now(),
    }
    if ch, ok := subscribers.Load(n.UserID); ok {
        select {
        case ch.(chan Notification) <- n:
        default:
        }
    }
    return c.JSON(n)
})

app.Get("/notifications/stream/:userID", func(c fiber.Ctx) error {
    uid := c.Params("userID")
    ch := make(chan Notification, 8)
    subscribers.Store(uid, ch)
    defer subscribers.Delete(uid)
    // SSE writer — ch'den oku, data: JSON\\n\\n yaz
    return nil // stream impl.
})
```""",
    dene="""1. REST ile bildirim oluştur; SSE stream'de anında gör.
2. İki kullanıcı — cross-user leak olmamalı.
3. Subscriber yokken POST — REST yine 200.""",
    hatalar=[
        ("Global broadcast — user filter yok", "userID bazlı channel"),
        ("Subscriber leak disconnect'te", "defer subscribers.Delete"),
        ("Blocking send", "select default veya buffer"),
        ("Bildirim kalıcılığı yok", "DB + queue (5.5 modülü)"),
    ],
    quiz=[
        ("SSE vs WS bildirim?", "SSE feed; WS kişisel duplex"),
        ("Subscriber map key?", "userID"),
        ("Offline kullanıcı?", "Queue/DB — stream kaçırır"),
    ],
    odev="REST geçmiş + SSE canlı minimal bildirim servisi; user izolasyon testi dokümante et.",
    next_file="05-05-01-goroutine-ile-basit-job.md",
    next_title="Ders 5.5.1 — Goroutine ile basit job",
))

# ── Modül 5.5 — Arka Plan İşleri ───────────────────────────────────

LESSONS.append(dict(
    filename="05-05-01-goroutine-ile-basit-job.md",
    num="5.5.1",
    title="Goroutine ile basit job",
    sure="~35 dk",
    prereq="Modül 5.4; 1.6",
    nedir="""HTTP handler içinde ağır işi **goroutine** ile arka plana atmak basit job pattern'idir. Handler hemen 202 Accepted döner; işlem async devam eder.

E-posta gönderme, thumbnail üretme, webhook retry gibi "fire-and-forget" senaryolar — dikkatli kullanılmalı.""",
    neden="""Kullanıcı bekletmemek:

- Uzun PDF render HTTP timeout aşar
- Basit prototip için queue'suz başlangıç
- Worker pool (5.5.2) öncesi adım""",
    nasil="""```go
app.Post("/reports", func(c fiber.Ctx) error {
    var req struct {
        Email string `json:"email"`
        Range string `json:"range"`
    }
    if err := c.Bind().Body(&req); err != nil {
        return err
    }

    jobID := uuid.NewString()
    go func(email, rng, id string) {
        defer func() {
            if r := recover(); r != nil {
                slog.Error("job panic", slog.Any("recover", r), slog.String("job_id", id))
            }
        }()
        slog.Info("job start", slog.String("job_id", id))
        time.Sleep(5 * time.Second) // simüle ağır iş
        slog.Info("job done", slog.String("job_id", id), slog.String("email", email))
    }(req.Email, req.Range, jobID)

    return c.Status(fiber.StatusAccepted).JSON(fiber.Map{
        "job_id": jobID,
        "status": "queued",
    })
})
```

| Risk | Azaltma |
|------|---------|
| Sınırsız goroutine | Worker pool |
| Panic crash | defer recover |
| Durum takibi yok | job_id + store |""",
    dene="""1. POST sonrası hemen 202 al — 5 sn beklemeden.
2. Log'da job start/done sırasını gör.
3. Kaslı panic inject — sunucu ayakta kalmalı (recover).""",
    hatalar=[
        ("Sınırsız go func() trafikte", "Buffered queue + pool"),
        ("Context/Trace kopuk", "job_id ile log correlation"),
        ("Handler'dan local değişken capture hatası", "Parametre olarak geçir"),
        ("Shutdown'da job yarım", "WaitGroup veya drain (5.5.3)"),
    ],
    quiz=[
        ("Neden 202 Accepted?", "İş kabul edildi, henüz tamamlanmadı"),
        ("go func param neden?", "Closure capture bug önleme"),
        ("defer recover neden?", "Job panic sunucuyu düşürmesin"),
    ],
    odev="job_id dönen async report endpoint + slog; panic simülasyon testi.",
    next_file="05-05-02-worker-pool-pattern.md",
    next_title="Ders 5.5.2 — Worker pool pattern",
))

LESSONS.append(dict(
    filename="05-05-02-worker-pool-pattern.md",
    num="5.5.2",
    title="Worker pool pattern",
    sure="~45 dk",
    prereq="Ders 5.5.1",
    nedir="""**Worker pool**, sabit sayıda goroutine'in paylaşımlı job kanalından iş almasıdır. Sınırsız `go func()` yerine backpressure ve kaynak üst sınırı sağlar.""",
    neden="""10.000 eşzamanlı istek = 10.000 goroutine riski. Pool:

- Worker sayısı = CPU * katsayı
- Buffered channel queue derinliği
- Reject veya 503 when full""",
    nasil="""```go
type Job struct {
    ID   string
    Work func() error
}

func StartPool(workers int, queueSize int) (chan<- Job, func()) {
    jobs := make(chan Job, queueSize)
    var wg sync.WaitGroup

    for i := 0; i < workers; i++ {
        wg.Add(1)
        go func(workerID int) {
            defer wg.Done()
            for job := range jobs {
                if err := job.Work(); err != nil {
                    slog.Error("job fail", slog.String("id", job.ID), slog.Any("err", err))
                }
            }
        }(i)
    }

    shutdown := func() {
        close(jobs)
        wg.Wait()
    }
    return jobs, shutdown
}

// main
jobs, shutdownPool := StartPool(4, 100)
defer shutdownPool()

app.Post("/tasks", func(c fiber.Ctx) error {
    id := uuid.NewString()
    select {
    case jobs <- Job{ID: id, Work: func() error { /* ... */ return nil }}:
        return c.JSON(fiber.Map{"job_id": id})
    default:
        return fiber.NewError(fiber.StatusServiceUnavailable, "queue full")
    }
})
```""",
    dene="""1. queueSize=2, workers=1 — 10 hızlı POST; 503 gözlemle.
2. Worker log'unda job sırasını izle.
3. shutdownPool ile kalan job'ların bittiğini doğrula.""",
    hatalar=[
        ("Unbuffered channel deadlock", "Buffer veya select default"),
        ("close(jobs) unutma shutdown'da", "Worker'lar range'den çıksın"),
        ("Work closure capture loop bug", "Job struct'a değer kopyala"),
        ("Worker sayısı = GOMAXPROCS*10 körü", "Benchmark ile ayarla"),
    ],
    quiz=[
        ("Worker pool ne sınırlar?", "Eşzamanlı job goroutine sayısı"),
        ("Queue full ne dönmeli?", "503 veya retry-after"),
        ("close(jobs) etkisi?", "Worker loop sonlanır"),
    ],
    odev="4 worker, 50 buffer pool + metrics (queue depth gauge); load test notu.",
    next_file="05-05-03-context-ile-job-iptali.md",
    next_title="Ders 5.5.3 — `context` ile job iptali",
))

LESSONS.append(dict(
    filename="05-05-03-context-ile-job-iptali.md",
    num="5.5.3",
    title="`context` ile job iptali",
    sure="~40 dk",
    prereq="Ders 5.5.2; 1.6.5",
    nedir="""**context.Context**, job'lara deadline, iptal sinyali ve değer taşır. `ctx.Done()` ile uzun işlem kesilir; graceful shutdown'da bekleyen job'lar iptal edilir.""",
    neden="""Shutdown ve timeout:

- Kullanıcı isteği iptal → arka plan iş gereksiz devam etmesin
- 30 dk rapor job'u 5 dk timeout
- Parent trace context job'a propagate""",
    nasil="""```go
app.Post("/export", func(c fiber.Ctx) error {
    ctx, cancel := context.WithTimeout(c.Context(), 2*time.Minute)
    // NOT: handler return edince cancel — job kendi ctx almalı
    jobCtx, jobCancel := context.WithTimeout(context.Background(), 2*time.Minute)

    jobID := uuid.NewString()
    go func() {
        defer jobCancel()
        if err := runExport(jobCtx, jobID); err != nil {
            if errors.Is(err, context.Canceled) {
                slog.Info("job canceled", slog.String("id", jobID))
                return
            }
            slog.Error("job error", slog.Any("err", err))
        }
    }()
    _ = ctx
    _ = cancel
    return c.JSON(fiber.Map{"job_id": jobID})
})

func runExport(ctx context.Context, id string) error {
    for step := 0; step < 100; step++ {
        select {
        case <-ctx.Done():
            return ctx.Err()
        default:
            time.Sleep(100 * time.Millisecond)
        }
    }
    return nil
}
```

### Shutdown entegrasyonu

```go
shutdownCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()
_ = app.ShutdownWithContext(shutdownCtx)
jobCancelAll() // global job registry
```""",
    dene="""1. Export başlat; 5 sn sonra client disconnect — job devam mı iptal mi karar ver ve test et.
2. Timeout 1s ile uzun job — context.DeadlineExceeded.
3. Graceful shutdown sırasında job log'u.""",
    hatalar=[
        ("Handler ctx job'a aynen", "Handler bitince cancel olabilir — ayrı ctx"),
        ("ctx.Done() kontrol yok loop'ta", "select ile periyodik kontrol"),
        ("jobCancel unutma", "defer jobCancel goroutine içinde"),
        ("Cancel reason loglanmıyor", "ctx.Err() ile ayır"),
    ],
    quiz=[
        ("context.WithTimeout ne?", "Süre dolunca otomatik cancel"),
        ("ctx.Done() ne döner?", "Cancel/deadline channel"),
        ("Shutdown'da job?", "Cancel + WaitGroup drain"),
    ],
    odev="Cancel edilebilir export job + shutdown demo; iptal log örneği.",
    next_file="05-05-04-cron-job-robfig-cron.md",
    next_title="Ders 5.5.4 — Cron job: `robfig/cron`",
))

LESSONS.append(dict(
    filename="05-05-04-cron-job-robfig-cron.md",
    num="5.5.4",
    title="Cron job: `robfig/cron`",
    sure="~40 dk",
    prereq="Ders 5.5.3",
    nedir="""**Cron job**, zamanlanmış tekrarlayan arka plan görevidir. `github.com/robfig/cron/v3` Go ekosisteminde standart kütüphanedir — `@daily`, `0 */6 * * *` gibi ifadeler.

Fiber uygulaması içinde ayrı goroutine'de cron scheduler çalışır.""",
    neden="""Periyodik bakım:

- Gece rapor üretimi
- Cache warm-up
- Süresi dolmuş session temizliği
- Health check ping""",
    nasil="""```bash
go get github.com/robfig/cron/v3
```

```go
import "github.com/robfig/cron/v3"

func main() {
    app := fiber.New()
    app.Get("/health", func(c fiber.Ctx) error { return c.SendStatus(204) })

    c := cron.New(cron.WithSeconds()) // opsiyonel saniye alanı
    _, _ = c.AddFunc("0 0 2 * * *", func() { // her gün 02:00
        slog.Info("nightly cleanup start")
        // cleanup logic
    })
    _, _ = c.AddFunc("@every 5m", func() {
        slog.Info("metrics snapshot")
    })
    c.Start()
    defer c.Stop()

    go func() { _ = app.Listen(":3000") }()
    // main block veya signal wait
}
```

| İfade | Anlam |
|-------|-------|
| `@daily` | Gece yarısı |
| `@every 1h` | Saatlik |
| `0 */15 * * * *` | 15 dk (seconds cron) |""",
    dene="""1. `@every 10s` ile test job — log tekrarını gör.
2. Stop() sonrası yeni tick gelmemeli.
3. Job içinde panic — recover ile sunucu koru.""",
    hatalar=[
        ("Uzun job overlap", "Skip if still running mutex"),
        ("Cron timezone belirsiz", "cron.WithLocation load"),
        ("Job HTTP handler'da", "Ayrı scheduler goroutine"),
        ("Stop unutma shutdown", "defer c.Stop()"),
    ],
    quiz=[
        ("robfig/cron ne?", "Zamanlanmış Go fonksiyon çalıştırıcı"),
        ("@every vs crontab?", "@every interval; crontab wall clock"),
        ("Overlap riski?", "Uzun job bir sonraki tick'i kaçırır veya üst üste biner"),
    ],
    odev="2 cron job (cleanup + snapshot) + overlap mutex; schedule tablosu README'de.",
    next_file="05-05-05-message-queue-nats-rabbitmq-giris.md",
    next_title="Ders 5.5.5 — Message queue: NATS / RabbitMQ (giriş)",
))

LESSONS.append(dict(
    filename="05-05-05-message-queue-nats-rabbitmq-giris.md",
    num="5.5.5",
    title="Message queue: NATS / RabbitMQ (giriş)",
    sure="~50 dk",
    prereq="Ders 5.5.4",
    nedir="""**Message queue**, producer (Fiber API) ile consumer (worker) arasında async tampon sağlar. **NATS** hafif pub/sub; **RabbitMQ** exchange/queue routing ile kurumsal messaging.

Fire-and-forget goroutine yerine kalıcı, retry destekli job kuyruğu.""",
    neden="""Güvenilir async iş:

- API hızlı 202 döner — job queue'da
- Worker scale ayrı
- Retry, DLQ (dead letter queue)
- Crash sonrası mesaj kaybı azalır (persistency mode'a bağlı)""",
    nasil="""### NATS publish (Fiber handler)

```go
import "github.com/nats-io/nats.go"

nc, _ := nats.Connect(nats.DefaultURL)
defer nc.Close()

app.Post("/orders", func(c fiber.Ctx) error {
    body := c.Body()
    if err := nc.Publish("orders.created", body); err != nil {
        return err
    }
    return c.Status(202).JSON(fiber.Map{"status": "queued"})
})
```

### Worker (ayrı process)

```go
nc, _ := nats.Connect(nats.DefaultURL)
_, _ = nc.Subscribe("orders.created", func(m *nats.Msg) {
    slog.Info("process order", slog.ByteString("data", m.Data))
    // iş mantığı
})
select {}
```

### RabbitMQ (konsept)

```
Exchange (topic) → Queue → Consumer
Fiber POST → amqp.Publish → worker Consume
```

| Sistem | Güç |
|--------|-----|
| NATS | Düşük latency pub/sub |
| RabbitMQ | Routing, DLQ, kurumsal |""",
    dene="""1. NATS docker; publish + subscribe loop test.
2. Worker kapalıyken 10 mesaj — worker açılınca işlensin (NATS core'da persist sınırlı — JetStream notu).
3. Fiber sadece publish — worker ayrı binary.""",
    hatalar=[
        ("Sync publish handler'da ağır", "Sadece enqueue; iş worker'da"),
        ("Ack/retry yok", "Production'da JetStream veya RabbitMQ ack"),
        ("Mesaj schema yok", "JSON contract + version"),
        ("Queue consumer Fiber içinde scale", "Ayrı worker deployment"),
    ],
    quiz=[
        ("NATS Publish ne?", "Subject'e mesaj gönder"),
        ("Neden queue?", "Decouple + buffer + retry"),
        ("Fiber rolü?", "Producer — HTTP kabul, mesaj publish"),
    ],
    odev="NATS minimal order flow diyagramı + Fiber publish + worker subscribe kodu.",
    next_file="05-05-06-email-gonderme-jobu-ornegi.md",
    next_title="Ders 5.5.6 — Email gönderme job'u örneği",
))

LESSONS.append(dict(
    filename="05-05-06-email-gonderme-jobu-ornegi.md",
    num="5.5.6",
    title="Email gönderme job'u örneği",
    sure="~45 dk",
    prereq="Ders 5.5.5",
    nedir="""**Email job**, kullanıcı kayıt, şifre sıfırlama gibi olaylarda SMTP/API üzerinden mail gönderimini async yapar. Fiber handler kuyruğa yazar; worker `net/smtp` veya SendGrid/Resend API çağırır.

Bu ders Bölüm 5 kapanışı — queue + worker + template birleşimi.""",
    neden="""SMTP sync handler'da:

- 2–5 sn gecikme kullanıcıya
- SMTP timeout tüm request'i etkiler
- Retry logic handler'da karmaşık""",
    nasil="""### Job payload

```go
type EmailJob struct {
    ID      string `json:"id"`
    To      string `json:"to"`
    Subject string `json:"subject"`
    Body    string `json:"body"`
}
```

### Fiber — kuyruğa al

```go
app.Post("/users/register", func(c fiber.Ctx) error {
    var in struct{ Email, Name string `json:"email,name"` }
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    job := EmailJob{
        ID: uuid.NewString(), To: in.Email,
        Subject: "Hoş geldin", Body: fmt.Sprintf("Merhaba %s", in.Name),
    }
    payload, _ := json.Marshal(job)
    if err := nc.Publish("email.send", payload); err != nil {
        return err
    }
    return c.Status(201).JSON(fiber.Map{"ok": true})
})
```

### Worker — SMTP (dev: Mailhog)

```go
func sendSMTP(job EmailJob) error {
    addr := "localhost:1025" // Mailhog
    msg := []byte(fmt.Sprintf("To: %s\\r\\nSubject: %s\\r\\n\\r\\n%s", job.To, job.Subject, job.Body))
    return smtp.SendMail(addr, nil, "noreply@app.local", []string{job.To}, msg)
}

nc.Subscribe("email.send", func(m *nats.Msg) {
    var job EmailJob
    if json.Unmarshal(m.Data, &job) != nil {
        return
    }
    if err := sendSMTP(job); err != nil {
        slog.Error("email fail", slog.String("id", job.ID), slog.Any("err", err))
        // retry / DLQ stratejisi
    }
})
```

| Ortam | Araç |
|-------|------|
| Dev | Mailhog |
| Prod | SendGrid, SES, Resend |""",
    dene="""1. Mailhog docker + register POST — UI'da mail gör.
2. SMTP kapalı worker — error log + retry taslağı.
3. job_id ile log correlation.""",
    hatalar=[
        ("SMTP sync handler", "Queue + worker"),
        ("HTML injection template", "Escape user name"),
        ("Secret SMTP repo'da", "Env / secret manager"),
        ("Retry sınırsız", "Max retry + DLQ"),
    ],
    quiz=[
        ("Email neden async?", "SMTP latency ve timeout izolasyonu"),
        ("Mailhog ne?", "Dev SMTP test yakalayıcı"),
        ("DLQ ne?", "Başarısız mesajların ayrı kuyruğu"),
    ],
    odev="Register → NATS → SMTP worker uçtan uca demo; Mailhog ekran notu + hata retry planı.",
    next_file=None,
    next_title=None,
))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    written = 0
    for d in LESSONS:
        filename, body = L(**d)
        path = OUT / filename
        path.write_text(body, encoding="utf-8")
        written += 1
        print(f"  wrote {path.relative_to(ROOT)}")
    print(f"\nToplam {written} ders yazildi.")
    if written != 39:
        raise SystemExit(f"Beklenen 39 ders, yazilan {written}")


if __name__ == "__main__":
    main()
