# -*- coding: utf-8 -*-
"""Modül 2.1–2.3 ders verisi (36 ders)."""
from __future__ import annotations

LESSONS: list[dict] = []

LESSONS.append(dict(
    file="01-01-fiber-nedir-fasthttp-vs-net-http.md",
    num="2.1.1",
    title="Fiber nedir? fasthttp vs net/http",
    level="🟢",
    sure="25 dk",
    prereq="Temel Go HTTP bilgisi",
    nedir="""Fiber, Go için yüksek performanslı bir web framework'tür ve `fasthttp` üstüne kuruludur.

**Benzetme:** `net/http` bir şehir içi otobüs gibiyse, Fiber kısa mesafe için optimize edilmiş metro hattı gibidir.

| Katman | Fiber v3 | Klasik net/http |
|---|---|---|
| Çekirdek | `fasthttp` | stdlib |
| Hedef | Düşük gecikme, yüksek throughput | Taşınabilirlik, sadelik |
| API stili | Express benzeri | HandlerFunc odaklı |
""",
    neden="""Ne kullandığını bilmezsen ölçekleme anında yanlış beklentiye girersin.
`fasthttp` tabanlı yaklaşım, düşük allocation ve hızlı routing ile özellikle API servislerinde fark yaratır.""",
    nasil="""```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/engine", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "framework": "fiber v3",
            "core":      "fasthttp",
        })
    })
    app.Listen(":3000")
}
```""",
    dene="""1. `go run .` ile servisi başlat.
2. `/engine` endpoint'ini çağır.
3. Aynı endpoint'i `net/http` ile yazıp kaba bir karşılaştırma notu çıkar.

```bash
curl http://localhost:3000/engine
```""",
    hatalar=[
        ("Fiber'ı net/http drop-in replacement sanmak", "Mimari farkları ve adapter ihtiyacını not et"),
        ("Performansı sadece benchmark ile yorumlamak", "Gerçek trafik paterniyle ölçüm yap"),
    ],
    quiz=[
        ("Fiber hangi çekirdek kütüphaneyi kullanır?", "fasthttp"),
        ("net/http yerine Fiber seçimi en çok neyi etkiler?", "Performans profili ve API kullanım stilini"),
    ],
    odev="""Aynı JSON çıktısını hem Fiber hem `net/http` ile üret; satır sayısı, okunabilirlik ve ortalama cevap süresi için kısa karşılaştırma tablosu hazırla.""",
    next_link="01-02-express-js-benzeri-api-route-middleware-handler-zinciri.md",
    next_title="Ders 2.1.2 — Express.js benzeri API",
))

LESSONS.append(dict(
    file="01-02-express-js-benzeri-api-route-middleware-handler-zinciri.md",
    num="2.1.2",
    title="Express.js benzeri API — route, middleware, handler zinciri",
    level="🟢",
    sure="25 dk",
    prereq="2.1.1",
    nedir="""Fiber v3, Node.js/Express'e benzer bir akış sunar: route tanımlarsın, middleware eklersin, handler zinciriyle işi bitirirsin.

**Benzetme:** Havalimanı güvenlik hattı gibi; kimlik kontrolü, bagaj kontrolü, sonra kapı.""",
    neden="""Ekipte JavaScript geçmişi olan geliştiriciler varsa onboarding süresi ciddi kısalır.
Middleware zinciri kod tekrarını azaltır ve policy'leri merkezileştirir.""",
    nasil="""```go
app := fiber.New()

app.Use(func(c fiber.Ctx) error {
    c.Locals("request_id", "req-42")
    return c.Next()
})

app.Get("/orders/:id",
    func(c fiber.Ctx) error {
        if c.Params("id") == "0" {
            return c.Status(400).SendString("gecersiz id")
        }
        return c.Next()
    },
    func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"id": c.Params("id"), "rid": c.Locals("request_id")})
    },
)
```""",
    dene="""`/orders/0` ve `/orders/17` çağrılarını kıyasla.

```bash
curl -i http://localhost:3000/orders/0
curl -i http://localhost:3000/orders/17
```""",
    hatalar=[
        ("Middleware içinde `return c.Next()` unutmak", "Zinciri devam ettirmek için `Next` çağır"),
        ("Her iş kuralını global middleware'e koymak", "Scope'u route grubu seviyesinde tut"),
    ],
    quiz=[
        ("Handler zinciri niye faydalı?", "Sorumlulukları küçük adımlara bölüp tekrar kullanılabilirlik sağlar"),
        ("`c.Locals` en çok ne için kullanılır?", "İstek boyunca geçici veri taşımak için"),
    ],
    odev="""`/payments/:id` için üç aşamalı zincir yaz: doğrulama, yetki, cevap. Hangi aşamanın nerede kesildiğini logla.""",
    next_link="01-03-fiber-v3-mimarisi-app-router-ctx-arayuzu.md",
    next_title="Ders 2.1.3 — Fiber v3 mimarisi",
))

LESSONS.append(dict(
    file="01-03-fiber-v3-mimarisi-app-router-ctx-arayuzu.md",
    num="2.1.3",
    title="Fiber v3 mimarisi: App, Router, Ctx arayüzü",
    level="🟢",
    sure="30 dk",
    prereq="2.1.2",
    nedir="""Fiber v3'te ana bina `App`, kat planı `Router`, o anki ziyaretçi kartı ise `Ctx` arayüzüdür.

| Bileşen | Sorumluluk |
|---|---|
| `App` | Yaşam döngüsü, konfigürasyon |
| `Router` | Path + method eşleme |
| `Ctx` | İstek/yanıt erişimi |
""",
    neden="""Mimariyi bilmeden yazılan kod, büyüyünce karmaşa üretir.
`Ctx` arayüzünü doğru anlamak, test ve adapter kullanımını kolaylaştırır.""",
    nasil="""```go
type UserHandler struct{}

func (h UserHandler) GetProfile(c fiber.Ctx) error {
    userID := c.Params("id")
    return c.JSON(fiber.Map{"user_id": userID, "layer": "handler"})
}

func main() {
    app := fiber.New()
    h := UserHandler{}
    api := app.Group("/api")
    api.Get("/users/:id", h.GetProfile)
    app.Listen(":3000")
}
```""",
    dene="""`App -> Group -> Route` hiyerarşisini kağıda çiz.
Sonra `/api/users/99` çağrısı atıp hangi katmanın ne yaptığını not et.""",
    hatalar=[
        ("`Ctx`'i global değişkende saklamak", "Sadece istek kapsamı içinde kullan"),
        ("Router yapılarını dağınık dosyalamak", "Feature bazlı route kayıtları oluştur"),
    ],
    quiz=[
        ("`App` ile `Router` farkı nedir?", "App yaşam döngüsünü, Router eşlemeyi yönetir"),
        ("`Ctx` neden interface olarak önemlidir?", "Uyarlama ve test esnekliği sağlar"),
    ],
    odev="""Katmanlı mini yapı kur (`handlers`, `routes`, `main`) ve tek endpoint üzerinden mimari akışı README'de anlat.""",
    next_link="01-04-ilk-uygulama-hello-world.md",
    next_title="Ders 2.1.4 — İlk uygulama",
))

LESSONS.append(dict(
    file="01-04-ilk-uygulama-hello-world.md",
    num="2.1.4",
    title="İlk uygulama: Hello World",
    level="🟢",
    sure="20 dk",
    prereq="2.1.3",
    nedir="""Bu ders Fiber v3 ile sıfırdan çalışan ilk sunucuyu ayağa kaldırır.
Basit görünür ama import yolu, `Ctx` imzası ve `Listen` kullanımını doğru oturtur.""",
    neden="""Temeli sağlam atmadan ileri konularda hata ayıklamak zorlaşır.
İlk çalışan örnek, ortamın doğru kurulduğunu da doğrular.""",
    nasil="""```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba Fiber v3")
    })
    app.Listen(":3000")
}
```""",
    dene="""Çalıştır, sonra mesajı `"Merhaba Go"` yapıp tekrar dene.
`curl -i` ile status code ve body'yi birlikte gözlemle.""",
    hatalar=[
        ("`github.com/gofiber/fiber/v2` import etmek", "v3 için doğru modül yolunu kullan"),
        ("`func(c *fiber.Ctx)` imzası yazmak", "v3 imzasını `func(c fiber.Ctx) error` tut"),
    ],
    quiz=[
        ("Hello World örneğinde en kritik üç satır nedir?", "New, route tanımı, Listen"),
        ("`SendString` yerine ne zaman `JSON` kullanılır?", "Yapısal veri dönerken"),
    ],
    odev="""`/`, `/ping`, `/version` olmak üzere üç endpoint ekle; her biri farklı cevap tipi dönsün (`text`, `json`).""",
    next_link="01-05-fiber-new-ve-fiber-config-tum-onemli-ayarlar.md",
    next_title="Ders 2.1.5 — fiber.Config",
))

LESSONS.append(dict(
    file="01-05-fiber-new-ve-fiber-config-tum-onemli-ayarlar.md",
    num="2.1.5",
    title="fiber.New() ve fiber.Config — tüm önemli ayarlar",
    level="🟢",
    sure="40 dk",
    prereq="2.1.4",
    nedir="""`fiber.New(fiber.Config{...})`, uygulamanın davranış sözleşmesini belirler.

| Alan | Ne işe yarar? |
|---|---|
| `AppName` | Startup çıktısı/kimlik |
| `Immutable` | Body/params kopyalama güvenliği |
| `ErrorHandler` | Merkezi hata yanıtı |
| `EnablePrintRoutes` | Route tablosunu yazdırma |
| `BodyLimit` | Maksimum body boyutu |
| `StrictRouting` | `/x` ve `/x/` ayrımı |
| `CaseSensitive` | Path büyük/küçük harf hassasiyeti |
""",
    neden="""Doğru config, üretimde beklenmedik davranışları azaltır.
Yanlış bir `BodyLimit` veya `StrictRouting` ayarı bile API uyumluluğunu kırabilir.""",
    nasil="""```go
app := fiber.New(fiber.Config{
    AppName:           "Siparis API v3",
    Immutable:         true,
    EnablePrintRoutes: true,
    BodyLimit:         4 * 1024 * 1024, // 4MB
    StrictRouting:     true,
    CaseSensitive:     false,
    ErrorHandler: func(c fiber.Ctx, err error) error {
        return c.Status(500).JSON(fiber.Map{"hata": err.Error(), "app": "Siparis API v3"})
    },
})
```""",
    dene="""`StrictRouting` değerini `true/false` değiştir; `/users` ile `/users/` davranış farkını ölç.
Body limit testinde 5MB payload gönderip 413 bekle.""",
    hatalar=[
        ("Prod'da varsayılan ErrorHandler ile detay sızdırmak", "Merkezi ve kontrollü hata çıktısı tanımla"),
        ("BodyLimit'i çok yüksek bırakmak", "İhtiyaca göre sınırlandır"),
    ],
    quiz=[
        ("`Immutable` ve `BodyLimit` hangi riskleri azaltır?", "Bellek aliasing ve aşırı payload riskini"),
        ("`StrictRouting=true` neyi değiştirir?", "Slash sonu farklı path olarak ele alınır"),
    ],
    odev="""Kendi API'nin için config matrisi hazırla: geliştirme/prod için 6 kritik alanı tablo halinde karşılaştır.""",
    next_link="01-06-immutable-config-body-params-kopyalama.md",
    next_title="Ders 2.1.6 — Immutable",
))

LESSONS.append(dict(
    file="01-06-immutable-config-body-params-kopyalama.md",
    num="2.1.6",
    title="Immutable config — body/params kopyalama",
    level="🟢",
    sure="30 dk",
    prereq="2.1.5",
    nedir="""`Immutable`, `Ctx` içindeki geçici buffer'ları güvenli kullanman için kopyalama stratejisi uygular.
Özellikle body ve parametre değerlerini handler dışında saklıyorsan kritik hale gelir.""",
    neden="""Kopyalamadan saklanan referanslar sonraki isteklerde bozulabilir.
Bu, nadir görünen ama çok zor yakalanan veri tutarsızlığı hatalarına yol açar.""",
    nasil="""```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo/:id", func(c fiber.Ctx) error {
    id := c.Params("id")      // immutable açıkken güvenli kopya
    body := string(c.Body())  // kopyalanmış içerik
    return c.JSON(fiber.Map{"id": id, "body": body})
})
```""",
    dene="""`Immutable:false` ve `Immutable:true` ile benchmark yap.
Her durumda body'yi goroutine'e taşıyıp bozulma olup olmadığını gözlemle.""",
    hatalar=[
        ("Body bytes'ını global slice'ta tutmak", "Gerekirse explicit copy al"),
        ("Immutable açınca her şeyi bedava sanmak", "Kopyalama maliyeti olduğunu unutma"),
    ],
    quiz=[
        ("Immutable'ın temel amacı nedir?", "Geçici buffer referans riskini azaltmak"),
        ("Ne zaman özellikle gerekir?", "Veriyi handler ömrü dışına taşıdığında"),
    ],
    odev="""Aynı endpoint için immutable açık/kapalı iki profil üret; bellek ve doğruluk farklarını kısa raporla.""",
    next_link="01-07-listen-ve-listenconfig-birlesik-dinleme-api-si.md",
    next_title="Ders 2.1.7 — Listen ve ListenConfig",
))

LESSONS.append(dict(
    file="01-07-listen-ve-listenconfig-birlesik-dinleme-api-si.md",
    num="2.1.7",
    title="Listen ve ListenConfig — birleşik dinleme API'si",
    level="🟢",
    sure="35 dk",
    prereq="2.1.6",
    nedir="""Fiber v3'te `Listen` artık zengin `ListenConfig` ile birlikte çalışır.
TLS, prefork ve startup mesajı gibi kontrol noktaları tek akışta yönetilir.""",
    neden="""Sunucu ayağa kalkış davranışı üretimde kritiktir.
Tek noktadan yönetilen dinleme ayarları, ortama göre güvenli dağıtımı kolaylaştırır.""",
    nasil="""```go
app := fiber.New()

cfg := fiber.ListenConfig{
    EnablePrefork: false,
    CertFile:      "./certs/server.crt",
    CertKeyFile:   "./certs/server.key",
}

app.Get("/ready", func(c fiber.Ctx) error { return c.SendStatus(204) })
app.Listen(":3443", cfg)
```""",
    dene="""TLS dosyaları olmadan başlatıp hatayı incele; sonra doğru cert ile tekrar çalıştır.
`EnablePrefork` aç-kapa yapıp PID davranışını gözlemle.""",
    hatalar=[
        ("TLS dosya yollarını relative bırakıp ortamda şaşırmak", "Mutlak veya güvenli path yönetimi kullan"),
        ("Prefork'u Windows'ta Linux gibi beklemek", "OS davranış farklarını kontrol et"),
    ],
    quiz=[
        ("`ListenConfig` içinde TLS için hangi alanlar gerekir?", "`CertFile` ve `CertKeyFile`"),
        ("Prefork neyi amaçlar?", "Çoklu process ile yük dağıtımı"),
    ],
    odev="""`dev` ve `prod` için iki ayrı `ListenConfig` profili yaz; hangi ortamda hangi alanın niye açık olduğunu belgeye yaz.""",
    next_link="01-08-listener-ozel-listener.md",
    next_title="Ders 2.1.8 — app.Listener",
))

LESSONS.append(dict(
    file="01-08-listener-ozel-listener.md",
    num="2.1.8",
    title="Listener — özel listener",
    level="🟢",
    sure="30 dk",
    prereq="2.1.7",
    nedir="""`app.Listener(...)`, hazır `Listen` yerine kendi `net.Listener` örneğini Fiber'a vermeni sağlar.
Bu sayede socket seviyesinde daha fazla kontrol alırsın.""",
    neden="""Sıfır kesinti geçiş, özel ağ kuralları veya test senaryolarında custom listener şart olabilir.
Özellikle orchestrator entegrasyonlarında port/sock yönetimi önemlidir.""",
    nasil="""```go
package main

import (
    "log"
    "net"
    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/who", func(c fiber.Ctx) error { return c.SendString("custom listener") })

    ln, err := net.Listen("tcp", ":3000")
    if err != nil { log.Fatal(err) }
    log.Fatal(app.Listener(ln))
}
```""",
    dene="""`net.Listen("tcp", ":0")` ile rastgele port al ve gerçek portu logla.
Bu tekniği integration test başlangıcında kullan.""",
    hatalar=[
        ("Listener'ı kapatmayı unutarak test sızıntısı yaratmak", "Test sonunda `Close` çağır"),
        ("`Listen` ile `Listener`ı aynı anda kullanmak", "Tek dinleme yolu seç"),
    ],
    quiz=[
        ("`app.Listener` hangi tip bekler?", "`net.Listener`"),
        ("Ne zaman `Listen` yerine tercih edilir?", "Socket düzeyi kontrol gerektiğinde"),
    ],
    odev="""Unix socket üstünden çalışan küçük demo oluştur ve reverse proxy'den geçerek çağır.""",
    next_link="01-09-v2-v3-kirilma-degisiklikleri.md",
    next_title="Ders 2.1.9 — v2→v3 kırılmaları",
))

LESSONS.append(dict(
    file="01-09-v2-v3-kirilma-degisiklikleri.md",
    num="2.1.9",
    title="v2 → v3 kırılma değişiklikleri",
    level="🟢",
    sure="35 dk",
    prereq="2.1.8",
    nedir="""Fiber v3, bazı API yüzeylerinde v2 ile uyumsuz değişiklikler getirir.

| Konu | v2 | v3 |
|---|---|---|
| Import | `fiber/v2` | `fiber/v3` |
| Handler imzası | `func(*fiber.Ctx) error` benzeri kullanım kalıpları | `func(c fiber.Ctx) error` |
| Bazı yardımcılar | v2 davranışı | v3 düzenlemeleri |
| Ekosistem | eski middleware sürümleri | v3 uyumlu paket gereksinimi |
""",
    neden="""Kör migration, derleme hatası kadar davranış farkı da üretir.
Kırılma tablosu ile riskleri önceden görürsün.""",
    nasil="""```go
// v3 import
import "github.com/gofiber/fiber/v3"

app.Get("/migrate-check", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"status": "v3-ready"})
})
```""",
    dene="""Projende `v2` importlarını tarayıp liste çıkar.
Önce derleme hatalarını, sonra davranış değişikliklerini ayrı takip et.""",
    hatalar=[
        ("Import yolunu değiştirip middleware sürümlerini unutmamak", "Bağımlılıkları v3 uyumlu güncelle"),
        ("Sadece compile geçmesini başarı saymak", "Davranış testleri de çalıştır"),
    ],
    quiz=[
        ("Migration'da ilk kontrol nedir?", "Import ve handler imzaları"),
        ("Davranış regressions nasıl azaltılır?", "Karşılaştırmalı test setiyle"),
    ],
    odev="""Kendi projene özel `v2->v3 kırılma checklist` dosyası üret (en az 10 madde).""",
    next_link="01-10-fiber-migrate-to-v3-cli-gecis-araci.md",
    next_title="Ders 2.1.10 — fiber migrate --to v3",
))

LESSONS.append(dict(
    file="01-10-fiber-migrate-to-v3-cli-gecis-araci.md",
    num="2.1.10",
    title="fiber migrate --to v3 CLI geçiş aracı",
    level="🟢",
    sure="30 dk",
    prereq="2.1.9",
    nedir="""`fiber migrate --to v3`, kod tabanındaki bilinen dönüşümlerin bir kısmını otomatikleştiren CLI aracıdır.
Elle geçiş yükünü azaltır ama nihai doğrulama yine geliştiricide kalır.""",
    neden="""Büyük projede manuel arama-değiştir kırılgan ve zaman alıcıdır.
CLI, tekrarlı işi hızlandırır; ekip standardı sağlar.""",
    nasil="""```bash
# örnek akış
go install github.com/gofiber/cli@latest
fiber migrate --to v3
go test ./...
```

```go
import "github.com/gofiber/fiber/v3"
```""",
    dene="""Migration komutunu ayrı bir branch'te çalıştır.
Çıkan diff'i üç kategoriye ayır: güvenli, gözden geçir, manuel düzelt.""",
    hatalar=[
        ("CLI çalıştırıp test etmeden merge etmek", "Her zaman test + smoke kontrol yap"),
        ("Aracın her şeyi çözmesini beklemek", "Elle review zorunludur"),
    ],
    quiz=[
        ("`fiber migrate --to v3` neyi hızlandırır?", "Bilinen dönüşümlerin otomasyonunu"),
        ("Neden yine manuel review gerekir?", "Araç kapsamı sınırlı, davranış garantilemez"),
    ],
    odev="""Migration sonrası çıkan değişikliklerden 5 adedini seç; neden otomatik, neden manuel gerektiğini not et.""",
    next_link="01-11-fiber-cli-github-com-gofiber-cli.md",
    next_title="Ders 2.1.11 — Fiber CLI",
))

LESSONS.append(dict(
    file="01-11-fiber-cli-github-com-gofiber-cli.md",
    num="2.1.11",
    title="Fiber CLI (github.com/gofiber/cli)",
    level="🟢",
    sure="25 dk",
    prereq="2.1.10",
    nedir="""`github.com/gofiber/cli`, Fiber ekosisteminde proje üretimi ve yardımcı komutlar için merkezi bir araçtır.

| Komut | Amaç |
|---|---|
| `fiber new` | Yeni proje iskeleti |
| `fiber help` | Komut keşfi |
| `fiber migrate --to v3` | Geçiş otomasyonu |
""",
    neden="""CLI, ekipte ortak başlangıç kalıbı oluşturur.
Elle kurulum farklarını azaltıp onboarding süresini düşürür.""",
    nasil="""```bash
go install github.com/gofiber/cli@latest
fiber help
fiber new demo-fiber-app
```

```go
// Oluşan projede import satırı v3 olmalı:
import "github.com/gofiber/fiber/v3"
```""",
    dene="""CLI ile proje oluştur; elle oluşturduğun proje ile dosya yapısını karşılaştır.
Hangi varsayılanların işini hızlandırdığını listele.""",
    hatalar=[
        ("CLI sürümünü sabitlemeden CI'da çalıştırmak", "Gerekirse sürüm pinle"),
        ("Üretilen şablonu kör kabul etmek", "Kurumsal ihtiyaçlara göre sadeleştir"),
    ],
    quiz=[
        ("Fiber CLI'nin en büyük katkısı nedir?", "Tekrarlı başlangıç adımlarını standardize etmek"),
        ("`fiber new` sonrası ilk kontrol ne olmalı?", "Bağımlılık ve importların v3 uyumu"),
    ],
    odev="""CLI ile iki proje üret: API ve monolith. Klasör yapısı farklarını karşılaştıran kısa not yaz.""",
    next_link="02-01-app-hooks-ne-ise-yarar.md",
    next_title="Ders 2.2.1 — app.Hooks()",
))

LESSONS.append(dict(
    file="02-01-app-hooks-ne-ise-yarar.md",
    num="2.2.1",
    title="app.Hooks() — ne işe yarar?",
    level="🟡",
    sure="25 dk",
    prereq="2.1.11",
    nedir="""`app.Hooks()` yaşam döngüsü olaylarına fonksiyon bağlamanı sağlar.
Başlangıç/kapanış adımlarını route kodundan ayırarak temiz mimari sunar.""",
    neden="""Uygulama açılışında bağlantı hazırlama, kapanışta kaynak boşaltma gibi işler kritik ama route'lardan bağımsızdır.
Hook mekanizması bu sorumluluğu doğru katmana taşır.""",
    nasil="""```go
app := fiber.New()
h := app.Hooks()

h.OnPreStartupMessage(func() error {
    fmt.Println("startup oncesi hazirlik")
    return nil
})
```""",
    dene="""DB bağlantısı simülasyonu için startup hook'unda `time.Sleep` koy.
Sunucunun açılış sırasını terminal çıktısından gözlemle.""",
    hatalar=[
        ("Hook içinde panic fırlatıp kontrolsüz kapanmak", "Hata döndür ve merkezi logla"),
        ("İş mantığını hook'a taşımak", "Hook'u sadece yaşam döngüsü işleri için kullan"),
    ],
    quiz=[
        ("`app.Hooks()` hangi problemi çözer?", "Yaşam döngüsü olaylarını yönetir"),
        ("Hook ile route handler arasındaki temel fark?", "Biri sistem olayı, diğeri istek olayıdır"),
    ],
    odev="""Projene `OnPreStartupMessage` ve `OnPostShutdown` ekleyip hangi sırada çalıştıklarını loglarla doğrula.""",
    next_link="02-02-onprestartupmessage-onpoststartupmessage-banner-ozellestirme.md",
    next_title="Ders 2.2.2 — startup message hook'ları",
))

LESSONS.append(dict(
    file="02-02-onprestartupmessage-onpoststartupmessage-banner-ozellestirme.md",
    num="2.2.2",
    title="OnPreStartupMessage / OnPostStartupMessage — banner özelleştirme",
    level="🟡",
    sure="25 dk",
    prereq="2.2.1",
    nedir="""Bu hook'lar startup banner'ının öncesi ve sonrasında çalışır.
Log düzeni, ortama özel bilgi gösterimi ve açılış mesajı kontrolü için idealdir.""",
    neden="""Dağınık startup logları operasyon ekiplerinin işini zorlaştırır.
Düzenli banner akışıyla ortam bilgisi net görünür.""",
    nasil="""```go
h := app.Hooks()

h.OnPreStartupMessage(func() error {
    fmt.Println("[BOOT] config kontrolu")
    return nil
})

h.OnPostStartupMessage(func() error {
    fmt.Println("[BOOT] servis hazir")
    return nil
})
```""",
    dene="""Pre/Post mesajlarında farklı emoji ve metin kullan.
CI logunda açılış akışının okunabilirliğini değerlendir.""",
    hatalar=[
        ("Aşırı uzun banner yazdırmak", "Operasyonel olarak kısa ve anlamlı tut"),
        ("Hassas bilgiyi startup loguna basmak", "Secret değerlerini maskele"),
    ],
    quiz=[
        ("Pre ve Post farkı nedir?", "Biri startup mesajı öncesi, diğeri sonrası"),
        ("Banner özelleştirme niye önemlidir?", "Gözlenebilirlik ve operasyon hızı sağlar"),
    ],
    odev="""Kendi proje banner standardını yaz: hangi bilgileri göstereceğini ve gizleyeceğini tabloya dök.""",
    next_link="02-03-onpreshutdown-onpostshutdown-kapanis-sirasi.md",
    next_title="Ders 2.2.3 — shutdown hook'ları",
))

LESSONS.append(dict(
    file="02-03-onpreshutdown-onpostshutdown-kapanis-sirasi.md",
    num="2.2.3",
    title="OnPreShutdown / OnPostShutdown — kapanış sırası",
    level="🟡",
    sure="30 dk",
    prereq="2.2.2",
    nedir="""Kapanış hook'ları, servis dururken işlerin kontrollü bitirilmesini sağlar.
`OnPreShutdown` kapanmadan hemen önce, `OnPostShutdown` kapandıktan sonra çalışır.""",
    neden="""Graceful shutdown yapılmazsa yarım işlem, açık bağlantı ve veri kaybı riski oluşur.
Kapanış sırası üretim güvenilirliğinin parçasıdır.""",
    nasil="""```go
h := app.Hooks()

h.OnPreShutdown(func() error {
    fmt.Println("db pool kapatiliyor")
    return db.Close()
})

h.OnPostShutdown(func() error {
    fmt.Println("kapanis tamamlandi")
    return nil
})
```""",
    dene="""SIGTERM simüle et ve log sırasını doğrula.
Önce pre, sonra post mesajı geldiğini ispatla.""",
    hatalar=[
        ("Kapanışta uzun bloklayan iş yapmak", "Timeout ve context ile sınırla"),
        ("Kaynak kapatma hatalarını yok saymak", "Hata takibi ve alarm ekle"),
    ],
    quiz=[
        ("OnPreShutdown ne zaman çalışır?", "Sunucu kapanmadan hemen önce"),
        ("Neden kapanış sırası kritiktir?", "Kaynak sızıntısı ve veri kaybını engeller"),
    ],
    odev="""Kapanış playbook'u hazırla: hangi kaynağı hangi sırada kapattığını maddeler halinde yaz.""",
    next_link="02-04-onlisten-sunucu-basladiginda.md",
    next_title="Ders 2.2.4 — OnListen",
))

LESSONS.append(dict(
    file="02-04-onlisten-sunucu-basladiginda.md",
    num="2.2.4",
    title="OnListen — sunucu başladığında",
    level="🟡",
    sure="25 dk",
    prereq="2.2.3",
    nedir="""`OnListen`, soket dinlemeye başladığı an tetiklenir.
Gerçek port, host veya startup verisini tek yerden yakalamak için kullanılır.""",
    neden="""Özellikle `:0` gibi dinamik portlarda servis nerede ayağa kalktı bilgisini üretim loguna taşımak gerekir.
Health check orchestration bu bilgiye dayanabilir.""",
    nasil="""```go
app.Hooks().OnListen(func(ld fiber.ListenData) error {
    fmt.Printf("dinleniyor => %s://%s:%s\n", ld.Scheme, ld.Host, ld.Port)
    return nil
})
```""",
    dene="""Portu `:0` vererek başlat; `OnListen` çıktısında gerçek portu yakala.
Bu portla otomatik smoke test çalıştır.""",
    hatalar=[
        ("OnListen'i config doğrulaması için kullanmak", "Bu hook dinleme anına özeldir"),
        ("Hook içinde ağır IO yapmak", "Hızlı tut, gerekirse async devam ettir"),
    ],
    quiz=[
        ("OnListen parametresi hangi tiptedir?", "`fiber.ListenData`"),
        ("En yaygın kullanım senaryosu nedir?", "Dinleme bilgisini log/metric'e yazmak"),
    ],
    odev="""`OnListen` ile çıkan host/port'u bir readiness dosyasına yazıp test scriptinde oku.""",
    next_link="02-05-hook-go-app-listen-dogru-kullanim-blocking-tuzagi.md",
    next_title="Ders 2.2.5 — go app.Listen() blocking tuzağı",
))

LESSONS.append(dict(
    file="02-05-hook-go-app-listen-dogru-kullanim-blocking-tuzagi.md",
    num="2.2.5",
    title="Hook + go app.Listen() — doğru kullanım (blocking tuzağı)",
    level="🟡",
    sure="35 dk",
    prereq="2.2.4",
    nedir="""`app.Listen()` blocking çalışır; doğrudan `go app.Listen()` yapmak yaşam döngüsü yönetiminde yarış koşulu üretebilir.
Hook'larla birlikte doğru kapanış ve hata yönetimi tasarlanmalıdır.""",
    neden="""Yanlış goroutine kullanımı; testlerin erken bitmesi, shutdown'ın çalışmaması veya sessiz hata yutulması gibi sorunlar çıkarır.""",
    nasil="""```go
errCh := make(chan error, 1)

go func() {
    errCh <- app.Listen(":3000")
}()

select {
case err := <-errCh:
    if err != nil { log.Printf("listen hatasi: %v", err) }
case <-time.After(2 * time.Second):
    log.Println("sunucu ayakta")
}
```""",
    dene="""Yanlış örnek üret: `go app.Listen()` çağırıp ana goroutine'i hemen bitir.
Sonra `errCh` yaklaşımıyla düzelt ve farkı karşılaştır.""",
    hatalar=[
        ("Listen hatasını goroutine içinde kaybetmek", "Hata kanalına aktar"),
        ("Ana goroutine'i bekletmemek", "Signal/context ile yaşam döngüsü yönet"),
    ],
    quiz=[
        ("`go app.Listen()` neden tehlikeli olabilir?", "Blocking akış ve hata yönetimi bozulabilir"),
        ("Doğru modelde hangi yapı önerilir?", "Hata kanalı + signal tabanlı shutdown"),
    ],
    odev="""Graceful shutdown destekli minimal sunucu yaz; `Ctrl+C` sırasında hook sırasını logla.""",
    next_link="02-06-startup-message-ozellestirme-listendata-addinfo.md",
    next_title="Ders 2.2.6 — ListenData AddInfo",
))

LESSONS.append(dict(
    file="02-06-startup-message-ozellestirme-listendata-addinfo.md",
    num="2.2.6",
    title="Startup message özelleştirme (ListenData, AddInfo)",
    level="🟡",
    sure="30 dk",
    prereq="2.2.5",
    nedir="""`ListenData` içindeki bilgilerle startup mesajını zenginleştirip `AddInfo` benzeri ek metinlerle operasyonel görünürlük artırılır.
Amaç: "sunucu açıldı" yerine "hangi mod, hangi endpoint, hangi sürüm" cevabını vermek.""",
    neden="""İlk 30 saniye incident triage süresi için kritiktir.
Anlamlı startup mesajı tanılama süresini azaltır.""",
    nasil="""```go
app.Hooks().OnListen(func(ld fiber.ListenData) error {
    fmt.Printf("[START] %s://%s:%s | app=%s\n", ld.Scheme, ld.Host, ld.Port, "Egitim API")
    fmt.Println("[START] docs=/docs health=/ready version=v3")
    return nil
})
```""",
    dene="""Başlangıç çıktına ortam (`dev/prod`), commit ve health URL ekle.
Tek satırda okunabilir olacak şekilde formatla.""",
    hatalar=[
        ("Startup mesajına token/secrets basmak", "Hassas veriyi daima gizle"),
        ("Bilgiyi çok satıra dağıtıp okunabilirliği düşürmek", "Kompakt ve sabit format kullan"),
    ],
    quiz=[
        ("ListenData ile en kritik hangi bilgi alınır?", "Dinlenen host/port/scheme"),
        ("Startup mesajı neyi hızlandırır?", "Operasyonel teşhis ve doğrulama süreçlerini"),
    ],
    odev="""Kendi servisinin startup sözlüğünü oluştur: zorunlu 8 alan ve örnek çıktı paylaş.""",
    next_link="03-01-http-metodlari-get-post-put-patch-delete-head-options-trace.md",
    next_title="Ders 2.3.1 — HTTP metodları",
))

LESSONS.append(dict(
    file="03-01-http-metodlari-get-post-put-patch-delete-head-options-trace.md",
    num="2.3.1",
    title="HTTP metodları: Get, Post, Put, Patch, Delete, Head, Options, Trace",
    level="🟢",
    sure="35 dk",
    prereq="2.2.6",
    nedir="""Fiber, HTTP metodlarını ayrı route fonksiyonlarıyla açıkça tanımlar.
Bu, API sözleşmesinin okunabilir olmasını sağlar.""",
    neden="""Method semantiği yanlış kullanılırsa cache, idempotency ve client davranışı bozulur.""",
    nasil="""```go
app.Get("/users/:id", getUser)
app.Post("/users", createUser)
app.Put("/users/:id", replaceUser)
app.Patch("/users/:id", patchUser)
app.Delete("/users/:id", deleteUser)
app.Head("/users/:id", headUser)
app.Options("/users", optionsUsers)
app.Trace("/trace", traceEcho)
```""",
    dene="""Aynı path için farklı metodları çağır; dönen status kodlarını tabloya yaz.
`curl -X PATCH` ve `curl -I` ile HEAD davranışını test et.""",
    hatalar=[
        ("PATCH yerine PUT kullanarak kısmi güncelleme yapmak", "Semantiğe uygun metod seç"),
        ("OPTIONS'u tamamen yok saymak", "CORS ve keşif için destek planla"),
    ],
    quiz=[
        ("Idempotent metod örneği ver.", "PUT veya DELETE (uygulamaya göre)"),
        ("HEAD ne döndürür?", "Body olmadan başlıklar/status"),
    ],
    odev="""`/products` API'sinde 8 metodun en az 5'ini doğru semantik ile uygula ve test et.""",
    next_link="03-02-all-tum-metodlara-yanit.md",
    next_title="Ders 2.3.2 — All",
))

LESSONS.append(dict(
    file="03-02-all-tum-metodlara-yanit.md",
    num="2.3.2",
    title="All — tüm metodlara yanıt",
    level="🟢",
    sure="20 dk",
    prereq="2.3.1",
    nedir="""`app.All`, aynı path'e gelen tüm metodları tek handler'da yakalar.
Bakım endpoint'i veya fallback davranışlarda pratiktir.""",
    neden="""Her metodu tek tek yazmak gereksiz olduğu bazı durumlarda kodu sadeleştirir.""",
    nasil="""```go
app.All("/debug/echo", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "method": c.Method(),
        "path":   c.Path(),
    })
})
```""",
    dene="""GET, POST, DELETE ile aynı endpoint'e çağrı at.
Handler'ın metodu doğru raporladığını kontrol et.""",
    hatalar=[
        ("İş kurallarını `All` içinde şişirmek", "Sadece gerçekten ortak davranışlarda kullan"),
        ("Güvenlik kontrollerini metod bazlı yapmamak", "Gerekirse içeride metod switch uygula"),
    ],
    quiz=[
        ("`All` ne zaman mantıklı?", "Metoddan bağımsız ortak cevaplarda"),
        ("Ne zaman sakıncalı?", "Metod semantiği farklı iş akışlarında"),
    ],
    odev="""`/maintenance` için `All` endpoint'i yaz, sadece belirli IP'lere izin ver.""",
    next_link="03-03-route-gruplari-group-ve-prefix.md",
    next_title="Ders 2.3.3 — Group",
))

LESSONS.append(dict(
    file="03-03-route-gruplari-group-ve-prefix.md",
    num="2.3.3",
    title="Route grupları (Group) ve prefix",
    level="🟢",
    sure="25 dk",
    prereq="2.3.2",
    nedir="""`Group`, ortak prefix ve middleware altında route kümeleri oluşturur.
`/api/v1`, `/admin` gibi bölümlerde düzen sağlar.""",
    neden="""Büyüyen API'de route dağınıklığı teknik borç üretir.
Gruplama ile yetki, sürümleme ve gözlenebilirlik sadeleşir.""",
    nasil="""```go
api := app.Group("/api")
v1 := api.Group("/v1")

v1.Get("/users", listUsers)
v1.Post("/users", createUser)

admin := app.Group("/admin", authMiddleware)
admin.Get("/stats", adminStats)
```""",
    dene="""`/api/v1` altında 3 endpoint topla.
Admin grubuna farklı middleware bağlayıp davranışı kıyasla.""",
    hatalar=[
        ("Çok derin group zinciri kurmak", "Okunabilir olacak kadar katman kullan"),
        ("Prefix sonu slash karmaşası", "StrictRouting ayarıyla birlikte planla"),
    ],
    quiz=[
        ("Group'un iki ana faydası nedir?", "Prefix tekrarı azaltması ve ortak middleware"),
        ("Sürümleme için tipik kullanım?", "`/api/v1`, `/api/v2` grupları"),
    ],
    odev="""v1 ve v2 için ayrı grup aç; aynı kaynak için farklı response şeması uygula.""",
    next_link="03-04-route-parametreleri-id-wildcard-plus.md",
    next_title="Ders 2.3.4 — Parametreler",
))

LESSONS.append(dict(
    file="03-04-route-parametreleri-id-wildcard-plus.md",
    num="2.3.4",
    title="Route parametreleri: :id, wildcard *, plus +",
    level="🟢",
    sure="30 dk",
    prereq="2.3.3",
    nedir="""Fiber route'larda isimli parametre (`:id`), wildcard (`*`) ve plus (`+`) desenleri destekler.
Dinamik path eşleme bu dersin çekirdeğidir.""",
    neden="""Doğru pattern kullanımı hem güvenlik hem okunabilirlik sağlar.
Gereğinden geniş wildcard'lar hatalı eşleşme üretebilir.""",
    nasil="""```go
app.Get("/users/:id", func(c fiber.Ctx) error {
    return c.SendString("id=" + c.Params("id"))
})

app.Get("/files/*", func(c fiber.Ctx) error {
    return c.SendString("wildcard yakalandi")
})

app.Get("/docs/+", func(c fiber.Ctx) error {
    return c.SendString("plus route")
})
```""",
    dene="""`/users/7`, `/files/a/b/c` ve `/docs/x` çağrılarını dene.
Hangi pattern'in neyi yakaladığını not al.""",
    hatalar=[
        ("Geniş wildcard ile hassas path'leri yanlış yakalamak", "Önce spesifik route'ları tanımla"),
        ("Parametre doğrulamasını atlamak", "Constraint veya manuel doğrulama ekle"),
    ],
    quiz=[
        ("`:id` ile `*` farkı nedir?", "Biri segment bazlı, diğeri geniş yakalama"),
        ("Neden doğrulama gerekir?", "Beklenmeyen input'u kontrol etmek için"),
    ],
    odev="""`/assets/*` ve `/users/:id` için güvenli route örneği kur; test case ekle.""",
    next_link="03-05-route-constraints-id-int-slug-alpha-uuid-uuid.md",
    next_title="Ders 2.3.5 — Route constraints",
))

LESSONS.append(dict(
    file="03-05-route-constraints-id-int-slug-alpha-uuid-uuid.md",
    num="2.3.5",
    title="Route constraints — :id<int>, :slug<alpha>, :uuid<uuid>",
    level="🟢",
    sure="30 dk",
    prereq="2.3.4",
    nedir="""Constraint'ler route seviyesinde giriş doğrulaması sağlar.
Path parametresi daha route aşamasında filtrelenir.""",
    neden="""Geçersiz path'lerin handler'a kadar gelmesini engeller; hata yönetimi sadeleşir.""",
    nasil="""```go
app.Get("/users/:id<int>", func(c fiber.Ctx) error {
    return c.SendString("numeric id: " + c.Params("id"))
})

app.Get("/posts/:slug<alpha>", func(c fiber.Ctx) error {
    return c.SendString("alpha slug: " + c.Params("slug"))
})

app.Get("/orders/:uuid<uuid>", func(c fiber.Ctx) error {
    return c.SendString("uuid ok")
})
```""",
    dene="""`/users/42` ve `/users/abc` çağrılarını karşılaştır.
Constraint'in handler girişini nasıl daralttığını izle.""",
    hatalar=[
        ("Constraint'e güvenip tüm iş kuralını atlamak", "İş kuralı doğrulaması yine handler'da olmalı"),
        ("Yanlış constraint seçmek", "Veri tipine uygun kural belirle"),
    ],
    quiz=[
        ("Constraint neyi azaltır?", "Erken aşamada geçersiz route eşleşmelerini"),
        ("`:id<int>` başarısızsa ne olur?", "Route eşleşmez, diğer route/404 devreye girer"),
    ],
    odev="""Kendi API'nde en az 4 path parametresini constraint ile güncelle.""",
    next_link="03-06-custom-constraints-registercustomconstraint.md",
    next_title="Ders 2.3.6 — RegisterCustomConstraint",
))

LESSONS.append(dict(
    file="03-06-custom-constraints-registercustomconstraint.md",
    num="2.3.6",
    title="Custom constraints — RegisterCustomConstraint",
    level="🟢",
    sure="35 dk",
    prereq="2.3.5",
    nedir="""Yerleşik kurallar yetmezse `RegisterCustomConstraint` ile kendi constraint'ini yazarsın.
Örneğin Türkiye plaka kodu veya şirket içi ID formatı.""",
    neden="""Domain'e özgü kurallar route seviyesinde yakalanınca handler daha temiz ve güvenli kalır.""",
    nasil="""```go
app.RegisterCustomConstraint("plate", func(value string) bool {
    // Basit örnek: iki haneli il kodu ile başlasın
    if len(value) < 2 { return false }
    return value[0] >= '0' && value[0] <= '9' && value[1] >= '0' && value[1] <= '9'
})

app.Get("/cars/:plate<plate>", func(c fiber.Ctx) error {
    return c.SendString("plaka: " + c.Params("plate"))
})
```""",
    dene="""`34ABC123` ve `XX123` örnekleriyle custom constraint davranışını gözlemle.""",
    hatalar=[
        ("Constraint fonksiyonunda pahalı regex kullanımı", "Mümkünse hızlı doğrulama tercih et"),
        ("Yan etki üreten constraint yazmak", "Constraint saf fonksiyon olmalı"),
    ],
    quiz=[
        ("Custom constraint ne zaman gerekir?", "Yerleşik tipler domain kuralını karşılamadığında"),
        ("Constraint fonksiyonundan ne dönersin?", "Geçerliyse true, değilse false"),
    ],
    odev="""`tenant` parametresi için custom constraint yaz; sadece izinli tenant kodları geçsin.""",
    next_link="03-07-constraint-sistemi-checkconstraint-hata-mesajlari.md",
    next_title="Ders 2.3.7 — CheckConstraint",
))

LESSONS.append(dict(
    file="03-07-constraint-sistemi-checkconstraint-hata-mesajlari.md",
    num="2.3.7",
    title="Constraint sistemi — CheckConstraint, hata mesajları",
    level="🟢",
    sure="30 dk",
    prereq="2.3.6",
    nedir="""Constraint sistemi route eşleşmesini kontrol eder; `CheckConstraint` yaklaşımı ile doğrulama sonucunu net yönetirsin.
Amaç: kullanıcıya anlaşılır hata mesajı verebilmek.""",
    neden=""""404 oldu geçti" yaklaşımı yerine neden eşleşmediğini izleyebilmek debug süresini azaltır.""",
    nasil="""```go
app.Get("/age/:v<int>", func(c fiber.Ctx) error {
    // Route sadece int ile eşleştiği için parse riski azaldı
    return c.SendString("yas parametresi gecerli")
})

app.Use(func(c fiber.Ctx) error {
    return c.Status(404).JSON(fiber.Map{"hata": "constraint veya route eslesmedi"})
})
```""",
    dene="""Bilinçli olarak yanlış path gönder (`/age/abc`) ve ürettiğin hata gövdesini gözlemle.""",
    hatalar=[
        ("Constraint hatasını generic 500'e çevirmek", "404/400 semantiğini koru"),
        ("Kullanıcıya teknik iç detay dökmek", "Mesajı sade ve güvenli tut"),
    ],
    quiz=[
        ("Constraint başarısızlığında tipik sonuç?", "Route eşleşmez"),
        ("Neden özel hata mesajı faydalı?", "Tanı ve kullanıcı deneyimi iyileşir"),
    ],
    odev="""Constraint kaynaklı başarısızlıkları sayan bir metrik middleware'i yaz.""",
    next_link="03-08-routechain-express-tarzi-handler-zinciri.md",
    next_title="Ders 2.3.8 — RouteChain",
))

LESSONS.append(dict(
    file="03-08-routechain-express-tarzi-handler-zinciri.md",
    num="2.3.8",
    title="RouteChain — Express tarzı handler zinciri",
    level="🟢",
    sure="25 dk",
    prereq="2.3.7",
    nedir="""`RouteChain`, aynı route için adım adım handler akışı tanımlamayı kolaylaştırır.
Doğrulama, yetki, iş mantığı ayrımı netleşir.""",
    neden="""Tek handler içine her şeyi doldurmak yerine zincir yaklaşımı bakım maliyetini düşürür.""",
    nasil="""```go
chain := app.RouteChain("/checkout")

chain.Use(validateCart)
chain.Use(checkStock)
chain.Post("/", createOrder)
```""",
    dene="""Zincirde ikinci adımda hata döndür; üçüncü adımın çalışmadığını doğrula.""",
    hatalar=[
        ("Zincir sırasını rastgele belirlemek", "Önce doğrulama, sonra yetki/iş kuralı"),
        ("Aynı sorumluluğu iki handler'da tekrarlamak", "Tek sorumluluk prensibini koru"),
    ],
    quiz=[
        ("RouteChain'in en büyük artısı?", "Akışın okunabilir ve modüler olması"),
        ("Hata dönen handler'dan sonra ne olur?", "Akış kesilir, sonraki handler çalışmaz"),
    ],
    odev="""`/checkout` için 4 adımlı chain kur: input, auth, stok, oluşturma.""",
    next_link="03-09-route-prefix-encapsulation.md",
    next_title="Ders 2.3.9 — Route()",
))

LESSONS.append(dict(
    file="03-09-route-prefix-encapsulation.md",
    num="2.3.9",
    title="Route — prefix encapsulation",
    level="🟢",
    sure="25 dk",
    prereq="2.3.8",
    nedir="""`Route`, belirli bir prefix altında route tanımlarını kapsüllemeni sağlar.
`Group` benzeri düzenleme sunar ama farklı bir ifade tarzı ile.""",
    neden="""Feature bazlı route kapsüllemesi, modüler mimari ve kod sahipliğini iyileştirir.""",
    nasil="""```go
app.Route("/billing", func(r fiber.Router) {
    r.Get("/invoices", listInvoices)
    r.Post("/invoices", createInvoice)
    r.Get("/invoices/:id<int>", getInvoice)
})
```""",
    dene="""`/billing` altında üç endpoint oluştur.
Sonra aynı yapıyı başka dosyada modülleyip import et.""",
    hatalar=[
        ("Route içinde prefix'i tekrar tekrar yazmak", "Kapsülleme avantajını kullan"),
        ("Büyük route blokları", "Feature altına parçala"),
    ],
    quiz=[
        ("`Route` neyi kapsüller?", "Ortak prefix altındaki endpoint tanımlarını"),
        ("Ne zaman tercih edilir?", "Feature odaklı modüler route tanımlarında"),
    ],
    odev="""`/crm` için `Route` tabanlı mini modül yaz; müşteri listeleme ve ekleme endpoint'i ekle.""",
    next_link="03-10-named-routes-getroute-route-url-params.md",
    next_title="Ders 2.3.10 — Named routes",
))

LESSONS.append(dict(
    file="03-10-named-routes-getroute-route-url-params.md",
    num="2.3.10",
    title="Named routes — GetRoute, route.URL(params)",
    level="🟢",
    sure="30 dk",
    prereq="2.3.9",
    nedir="""Named route, path üretimini string birleştirme yerine tanımlı route isminden yapar.
`GetRoute` ve `route.URL(...)` ile güvenli link üretirsin.""",
    neden="""Hard-coded URL'ler refactor sırasında sessizce kırılır.
İsim bazlı üretim, değişiklik maliyetini düşürür.""",
    nasil="""```go
r := app.Get("/users/:id<int>", getUser)
r.Name("user.show")

app.Get("/links/:id<int>", func(c fiber.Ctx) error {
    route := app.GetRoute("user.show")
    url := route.URL("id", c.Params("id"))
    return c.JSON(fiber.Map{"user_url": url})
})
```""",
    dene="""Route path'ini `/members/:id<int>` olarak değiştir.
Named route kullanan kodun bozulmadan çalıştığını doğrula.""",
    hatalar=[
        ("Route ismi çakışması", "İsimlendirme konvansiyonu belirle (`domain.action`)"),
        ("Parametre anahtarını yanlış vermek", "URL üretirken route param adını birebir kullan"),
    ],
    quiz=[
        ("Named route neden güvenlidir?", "Path değişse de isme göre URL üretebilirsin"),
        ("`GetRoute` ne döndürür?", "İsimle kayıtlı route nesnesini"),
    ],
    odev="""Projende iki route'a isim ver ve bir endpoint içinde dinamik link üret.""",
    next_link="03-11-domain-routing-app-domain-api-example-com.md",
    next_title="Ders 2.3.11 — Domain routing",
))

LESSONS.append(dict(
    file="03-11-domain-routing-app-domain-api-example-com.md",
    num="2.3.11",
    title="Domain routing — app.Domain(\"api.example.com\")",
    level="🟢",
    sure="30 dk",
    prereq="2.3.10",
    nedir="""Domain routing, host adına göre farklı route setleri tanımlamayı sağlar.
`api.example.com` ve `admin.example.com` aynı uygulamada ayrılabilir.""",
    neden="""Multi-tenant veya panel/API ayrımı gereken mimarilerde host tabanlı ayrıştırma temiz çözüm sunar.""",
    nasil="""```go
api := app.Domain("api.example.com")
api.Get("/health", func(c fiber.Ctx) error { return c.SendString("api ok") })

admin := app.Domain("admin.example.com")
admin.Get("/health", func(c fiber.Ctx) error { return c.SendString("admin ok") })
```""",
    dene="""`Host` header'ını değiştirerek iki domain route'unu test et.
Reverse proxy arkasında host aktarımını doğrula.""",
    hatalar=[
        ("Host header güvenini kör kabul etmek", "Proxy güven katmanını doğru kur"),
        ("Domain route'ları local ortamda test etmemek", "hosts dosyası veya curl Host header kullan"),
    ],
    quiz=[
        ("Domain routing neye göre ayrım yapar?", "HTTP Host alanına göre"),
        ("Hangi senaryoda değerlidir?", "API/admin veya tenant bazlı ayrımlarda"),
    ],
    odev="""`api` ve `admin` domainleri için ayrı rate limit politikası uygula.""",
    next_link="03-12-otomatik-head-route-get-icin-disableautoregister.md",
    next_title="Ders 2.3.12 — Otomatik HEAD",
))

LESSONS.append(dict(
    file="03-12-otomatik-head-route-get-icin-disableautoregister.md",
    num="2.3.12",
    title="Otomatik HEAD route (GET için) — DisableAutoRegister",
    level="🟢",
    sure="25 dk",
    prereq="2.3.11",
    nedir="""Fiber GET route'ları için otomatik HEAD kaydı yapabilir.
`DisableAutoRegister` ile bu davranışı kontrol edebilirsin.""",
    neden="""Bazı sistemlerde HEAD davranışını tamamen özel yönetmek gerekir.
Otomatik kayıt, farkında olmadan istenmeyen endpoint yüzeyi oluşturabilir.""",
    nasil="""```go
app := fiber.New(fiber.Config{
    DisableAutoRegister: true,
})

app.Get("/reports/:id", getReport)
app.Head("/reports/:id", customHeadReport)
```""",
    dene="""Auto register açık/kapalı iki profil kur; `curl -I` sonuçlarını kıyasla.""",
    hatalar=[
        ("HEAD endpoint'ini hiç test etmemek", "GET kadar HEAD testleri de ekle"),
        ("Disable edip manuel HEAD yazmayı unutmak", "Gerekli route'ları explicit tanımla"),
    ],
    quiz=[
        ("DisableAutoRegister neyi etkiler?", "Otomatik route kayıt davranışını"),
        ("HEAD neden önemlidir?", "Body taşımadan metadata kontrolü sağlar"),
    ],
    odev="""İndirilebilir dosya endpoint'inde özel HEAD implementasyonu yaz.""",
    next_link="03-13-route-kaldirma-removeroute.md",
    next_title="Ders 2.3.13 — RemoveRoute",
))

LESSONS.append(dict(
    file="03-13-route-kaldirma-removeroute.md",
    num="2.3.13",
    title="Route kaldırma: RemoveRoute",
    level="🟢",
    sure="25 dk",
    prereq="2.3.12",
    nedir="""`RemoveRoute`, runtime'da belirli route'u devreden çıkarma ihtiyacı için kullanılır.
Geçici özellik kapatma veya bakım modunda işe yarar.""",
    neden="""Feature flag geçişlerinde endpoint'i tamamen kaldırmak bazen daha güvenli ve nettir.""",
    nasil="""```go
r := app.Get("/beta/report", betaReport)
r.Name("beta.report")

// koşula bağlı kaldırma
_ = app.RemoveRoute("GET", "/beta/report")
```""",
    dene="""Route kaldırmadan önce/sonra aynı endpoint'e istek at; davranış farkını kaydet.""",
    hatalar=[
        ("Kaldırma sonrası route ağacını düşünmemek", "Gerekirse RebuildTree kullan"),
        ("Kritik endpoint'i yanlışlıkla kaldırmak", "Feature flag + audit log ile yönet"),
    ],
    quiz=[
        ("RemoveRoute hangi senaryoda işe yarar?", "Runtime feature kapatma/bakım"),
        ("Kaldırma sonrası ne kontrol edilmeli?", "Route çözümleme ve test sonuçları"),
    ],
    odev="""Bakım modunda 2 endpoint kaldırıp operasyon sonrası geri ekleme prosedürü yaz.""",
    next_link="03-14-rebuildtree-route-agacini-yeniden-olustur.md",
    next_title="Ders 2.3.14 — RebuildTree",
))

LESSONS.append(dict(
    file="03-14-rebuildtree-route-agacini-yeniden-olustur.md",
    num="2.3.14",
    title="RebuildTree — route ağacını yeniden oluştur",
    level="🟢",
    sure="25 dk",
    prereq="2.3.13",
    nedir="""Dinamik route değişikliklerinden sonra `RebuildTree`, router'ın iç indekslerini yeniden kurar.
Bu, doğru eşleşme performansı için önemlidir.""",
    neden="""Route ekle/çıkar senaryolarında eski ağaçla çalışmak beklenmedik eşleşme üretebilir.""",
    nasil="""```go
// route değişikliklerinden sonra
if err := app.RebuildTree(); err != nil {
    log.Printf("agac yenileme hatasi: %v", err)
}
```""",
    dene="""Route kaldır/ekle akışı sonrası RebuildTree çağır.
Çağırmadan ve çağırdıktan sonra sonuç farkını test et.""",
    hatalar=[
        ("Dinamik değişiklikte RebuildTree'yi unutmak", "Değişiklik akışına standart adım ekle"),
        ("Sık sık gereksiz çağırmak", "Sadece route mutasyonu sonrası kullan"),
    ],
    quiz=[
        ("RebuildTree ne zaman gerekir?", "Runtime route mutasyonlarından sonra"),
        ("Hedefi nedir?", "Router iç yapısını güncel route setine senkronlamak"),
    ],
    odev="""Dinamik route yönetimi yapan mini admin endpoint'i yaz; değişiklik sonrası RebuildTree çağır.""",
    next_link="03-15-404-ve-405-handler-ozel-hata-sayfalari.md",
    next_title="Ders 2.3.15 — 404/405 handler",
))

LESSONS.append(dict(
    file="03-15-404-ve-405-handler-ozel-hata-sayfalari.md",
    num="2.3.15",
    title="404 ve 405 handler — özel hata sayfaları",
    level="🟢",
    sure="30 dk",
    prereq="2.3.14",
    nedir="""404 (bulunamadı) ve 405 (metod uygun değil) yanıtlarını özelleştirerek API deneyimini iyileştirebilirsin.""",
    neden="""Varsayılan hatalar müşteri uygulamalarında zayıf teşhis üretir.
Tutarlı hata şeması hata yönetimini kolaylaştırır.""",
    nasil="""```go
app.Use(func(c fiber.Ctx) error {
    return c.Status(404).JSON(fiber.Map{
        "error": "route_bulunamadi",
        "path":  c.Path(),
    })
})

app.Get("/only-get", func(c fiber.Ctx) error { return c.SendString("ok") })
```""",
    dene="""`/yok` ve `/only-get` için `POST` at.
404 ve 405 ayrımını çıktıda doğrula.""",
    hatalar=[
        ("Tüm hataları 404 döndürmek", "405 ve diğerlerini doğru ayır"),
        ("Hata yanıt formatını endpoint'ten endpoint'e değiştirmek", "Tek bir hata sözleşmesi kullan"),
    ],
    quiz=[
        ("404 ile 405 farkı nedir?", "Biri route yok, diğeri metod desteklenmiyor"),
        ("Özel hata gövdesi neden iyi?", "Client tarafı hata işleme daha tutarlı olur"),
    ],
    odev="""Kurumsal hata JSON şemasını çıkar; 404/405 için örnek response ekle.""",
    next_link="03-16-desteklenmeyen-http-metodu-501.md",
    next_title="Ders 2.3.16 — 501",
))

LESSONS.append(dict(
    file="03-16-desteklenmeyen-http-metodu-501.md",
    num="2.3.16",
    title="Desteklenmeyen HTTP metodu → 501",
    level="🟢",
    sure="25 dk",
    prereq="2.3.15",
    nedir="""501, sunucunun metodu tanımadığı/desteklemediği durumlar için kullanılır.
405'ten farkı, route bazlı değil yetenek bazlı olmaktır.""",
    neden="""Doğru status kodu istemciye doğru aksiyon sinyali verir.
Yanlış kod seçimi API tüketicisini yanıltır.""",
    nasil="""```go
app.Use(func(c fiber.Ctx) error {
    if c.Method() == "BREW" { // örnek hayali metod
        return c.Status(501).JSON(fiber.Map{"error": "method_not_implemented"})
    }
    return c.Next()
})
```""",
    dene="""`-X BREW` ile çağrı üret; 501 döndüğünü doğrula.
Sonra aynı path'te yanlış metod için 405 davranışıyla karşılaştır.""",
    hatalar=[
        ("405 yerine 501 döndürmek", "Önce route/metod desteği ayrımını yap"),
        ("Özel metodları güvenlik filtresiz geçirmek", "İzinli metod listesini net tanımla"),
    ],
    quiz=[
        ("501 ne anlatır?", "Sunucu metodun implementasyonuna sahip değil"),
        ("405'ten temel farkı?", "Route bazlı metod uyuşmazlığı değil, genel yetenek sorunu"),
    ],
    odev="""Metod denetim middleware'i yaz; 405/501 ayrımını testlerle belgeleyerek göster.""",
    next_link="03-17-handler-uyumlulugu-tablosu-17-handler-tipi.md",
    next_title="Ders 2.3.17 — 17 handler tipi",
))

LESSONS.append(dict(
    file="03-17-handler-uyumlulugu-tablosu-17-handler-tipi.md",
    num="2.3.17",
    title="Handler uyumluluğu tablosu (17 handler tipi)",
    level="🟢",
    sure="45 dk",
    prereq="2.3.16",
    nedir="""Fiber v3, route kaydında `handler any` kabul eder; `adapter.go` içindeki `toFiberHandler` fonksiyonu **17 farklı imzayı** otomatik dönüştürür.

Resmi case tablosu (`adapter.go` yorumlarıyla uyumlu):

| Case | Handler imzası | Grup |
|---:|---|---|
| 1 | `func(fiber.Ctx) error` | Fiber-native (kanonik) |
| 2 | `func(fiber.Ctx)` | Fiber-native (error yok sayılır) |
| 3 | `func(fiber.Req, fiber.Res) error` | Express tarzı |
| 4 | `func(fiber.Req, fiber.Res)` | Express tarzı |
| 5 | `func(fiber.Req, fiber.Res, func() error) error` | Express + next |
| 6 | `func(fiber.Req, fiber.Res, func() error)` | Express + next |
| 7 | `func(fiber.Req, fiber.Res, func()) error` | Express + next |
| 8 | `func(fiber.Req, fiber.Res, func())` | Express + next |
| 9 | `func(fiber.Req, fiber.Res, func(error))` | Express + next(err) |
| 10 | `func(fiber.Req, fiber.Res, func(error)) error` | Express + next(err) |
| 11 | `func(fiber.Req, fiber.Res, func(error) error)` | Express + next(err) |
| 12 | `func(fiber.Req, fiber.Res, func(error) error) error` | Express + next(err) |
| 13 | `http.HandlerFunc` | net/http (fasthttpadaptor) |
| 14 | `http.Handler` | net/http (fasthttpadaptor) |
| 15 | `func(http.ResponseWriter, *http.Request)` | net/http (fasthttpadaptor) |
| 16 | `fasthttp.RequestHandler` | fasthttp yerel |
| 17 | `func(*fasthttp.RequestCtx) error` | fasthttp + error dönüşü |

Her route metoduna (`Get`, `Post`, `Use`…) verdiğin handler argümanları bağımsız olarak bu tiplerden biri olabilir.""",
    neden="""Hangi handler stilini hangi katmanda kullanacağını bilirsen migration ve entegrasyon daha güvenli olur.
Case 1 en düşük maliyetli yoldur; case 13–15 adaptör sarmalayıcı ekler; case 16–17 doğrudan fasthttp semantiğine döner.""",
    nasil="""```go
package main

import (
    "net/http"

    "github.com/gofiber/fiber/v3"
    "github.com/valyala/fasthttp"
)

func main() {
    app := fiber.New()

    // Case 1 — kanonik Fiber v3
    app.Get("/c1", func(c fiber.Ctx) error {
        return c.SendString("case 1")
    })

    // Case 2 — error döndürmez
    app.Get("/c2", func(c fiber.Ctx) {
        _ = c.SendString("case 2")
    })

    // Case 13 — http.HandlerFunc
    app.Get("/c13", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.WriteHeader(http.StatusOK)
        _, _ = w.Write([]byte("case 13"))
    }))

    // Case 16 — fasthttp.RequestHandler
    app.Get("/c16", fasthttp.RequestHandler(func(ctx *fasthttp.RequestCtx) {
        ctx.SetStatusCode(fasthttp.StatusOK)
        ctx.SetBodyString("case 16")
    }))

    app.Listen(":3000")
}
```

**Performans notu:** Sıcak path'lerde case 1 tercih et; adaptör katmanı (13–15) ek allocation ekleyebilir.""",
    dene="""Üç farklı handler tipiyle aynı `/compat/*` alanında endpoint yaz.
Loglarda hangi adapter yolunun devreye girdiğini not et.""",
    hatalar=[
        ("Her yerde reflection fallback'e güvenmek", "Mümkünse native fiber imzayı tercih et"),
        ("Adapter maliyetini ölçmeden kritik path'e koymak", "Latency benchmark ile doğrula"),
    ],
    quiz=[
        ("En güvenli varsayılan handler tipi hangisi?", "`func(c fiber.Ctx) error`"),
        ("17 case tablosu neyi anlatır?", "Fiber'ın kabul ettiği handler uyumluluk yüzeyini"),
    ],
    odev="""Projendeki handler'ları sınıflandır: native, adapter, legacy. Her sınıf için iyileştirme planı yaz.""",
    next_link="03-18-net-http-ve-fasthttp-handler-destegi.md",
    next_title="Ders 2.3.18 — net/http ve fasthttp",
))

LESSONS.append(dict(
    file="03-18-net-http-ve-fasthttp-handler-destegi.md",
    num="2.3.18",
    title="net/http ve fasthttp handler desteği",
    level="🟢",
    sure="35 dk",
    prereq="2.3.17",
    nedir="""Fiber v3, hem `net/http` hem `fasthttp` handler'larını adapter ile çalıştırabilir.
Bu, mevcut kodu aşamalı taşıma stratejisinde avantaj sağlar.""",
    neden="""Tam yeniden yazım yerine kademeli migration maliyeti düşürür.
Eski servis parçalarını kontrollü biçimde yeni çekirdeğe bağlayabilirsin.""",
    nasil="""```go
// net/http handler
app.Get("/legacy-http", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
    w.WriteHeader(200)
    _, _ = w.Write([]byte("legacy net/http"))
}))

// fasthttp handler
app.Get("/legacy-fast", func(rc *fasthttp.RequestCtx) {
    rc.SetStatusCode(200)
    rc.SetBodyString("legacy fasthttp")
})
```""",
    dene="""Aynı payload'ı üç yolla döndür: native fiber, net/http adapter, fasthttp adapter.
Gecikme farkını kaba ölçümle karşılaştır.""",
    hatalar=[
        ("Adapter kullandığını unutup native performans beklemek", "Kritik path'lerde native'e geç"),
        ("Yanıt başlıklarını adapter farkı nedeniyle gözden kaçırmak", "Header testleri ekle"),
    ],
    quiz=[
        ("Adapter desteğinin temel faydası nedir?", "Kademeli geçişi kolaylaştırması"),
        ("En yüksek kontrol hangi stilde?", "Native fiber handler"),
    ],
    odev="""Legacy net/http endpoint'lerinden birini Fiber native'e çevir ve farkları not al.""",
    next_link="03-19-express-koa-tarzi-req-res-ve-next-callback-handler-lari.md",
    next_title="Ders 2.3.19 — Express/Koa tarzı handler'lar",
))

LESSONS.append(dict(
    file="03-19-express-koa-tarzi-req-res-ve-next-callback-handler-lari.md",
    num="2.3.19",
    title="Express/Koa tarzı req/res ve next callback handler'ları",
    level="🟢",
    sure="40 dk",
    prereq="2.3.18",
    nedir="""Fiber v3, adapter mekanizmasıyla Express/Koa tarzı `req`, `res`, `next` akışına benzer kalıpları da taşıyabilir.
Bu ders modülün kapanış dersi olarak "uyumluluk + doğru sınırlar" konusunu toplar.""",
    neden="""Node.js geçmişi olan ekiplerde geçiş maliyeti düşer; fakat native fiber stiline evrim planı şarttır.""",
    nasil="""```go
type Req struct{ Path string }
type Res struct{ Status int }
type Next func(error)

func expressLike(req *Req, res *Res, next Next) {
    if req.Path == "" {
        next(errors.New("bos path"))
        return
    }
    res.Status = 200
    next(nil)
}
```""",
    dene="""Express tarzı bir middleware zinciri taslağını çıkar.
Sonra aynı işi native Fiber middleware ile yeniden yazıp satır/sadelik karşılaştır.""",
    hatalar=[
        ("Express alışkanlığını birebir taşımak", "Fiber'ın native akışını hedefle"),
        ("`next(err)` benzeri hataları merkezi ErrorHandler'a bağlamamak", "Hata akışını tekleştir"),
    ],
    quiz=[
        ("Express/Koa tarzı destek neyi kolaylaştırır?", "Aşamalı kültürel ve teknik geçişi"),
        ("Uzun vadede hedef stil ne olmalı?", "Native Fiber v3 handler/middleware stili"),
    ],
    odev="""Kapanış görevi: Legacy Express benzeri bir akışı Fiber native'e dönüştür; kararlarını 1 sayfalık teknik notla açıkla.""",
    next_link=None,
    next_title=None,
))
