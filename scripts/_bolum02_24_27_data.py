# -*- coding: utf-8 -*-
"""Modül 2.4–2.7 ders verisi (53 ders)."""
from __future__ import annotations

LESSONS: list[dict] = []

LESSONS.append(dict(
    file="04-01-ctx-arayuzu-ve-defaultctx.md",
    num="2.4.1",
    title="Ctx arayüzü ve DefaultCtx",
    level="🟢",
    sure="30 dk",
    prereq="2.3.19",
    nedir="""Fiber v3'te her HTTP isteği `fiber.Ctx` **arayüzü** üzerinden yönetilir; varsayılan uygulama `DefaultCtx` struct'ı bu arayüzü karşılar.

**Benzetme:** `Ctx`, o anki misafirin kartı gibidir — kim geldi, ne istedi, ne cevap verildi hepsi bu kartta tutulur.

| Kavram | Rol |
|---|---|
| `fiber.Ctx` | İstek/yanıt API sözleşmesi |
| `DefaultCtx` | Standart uygulama |
| `c.App()` | İlgili `*fiber.App` referansı |
""",
    neden="""Handler'ları `Ctx` arayüzüne yazarsan test ve özelleştirme kolaylaşır.
`DefaultCtx`'in sınırlarını bilmeden `NewWithCustomCtx` gibi ileri konulara geçmek risklidir.""",
    nasil="""```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/ctx-info", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "method":  c.Method(),
            "path":    c.Path(),
            "app_nil": c.App() == nil,
        })
    })
    app.Listen(":3000")
}
```""",
    dene="""1. `/ctx-info` endpoint'ini çağır.
2. Handler imzasının `func(c fiber.Ctx) error` olduğunu doğrula.
3. `c.App()` ile uygulama referansına erişebildiğini kontrol et.""",
    hatalar=[
        ("v2'deki `*fiber.Ctx` pointer imzasını kullanmak", "v3'te değer arayüzü `fiber.Ctx` kullan"),
        ("Ctx'i goroutine'e kopyalayıp sonradan kullanmak", "Ctx yalnızca istek ömrü boyunca geçerlidir"),
    ],
    quiz=[
        ("Fiber v3'te handler imzası nasıldır?", "`func(c fiber.Ctx) error`"),
        ("DefaultCtx ne işe yarar?", "`fiber.Ctx` arayüzünün varsayılan uygulamasıdır"),
    ],
    odev="""`Ctx` arayüzünden en az 5 metodu (`Method`, `Path`, `IP`, `Hostname`, `Protocol`) kullanan bir debug endpoint yaz; her alanın ne anlattığını README'de açıkla.""",
    next_link="04-02-context-context-entegrasyonu-c-context.md",
    next_title="Ders 2.4.2 — context.Context entegrasyonu",
))

LESSONS.append(dict(
    file="04-02-context-context-entegrasyonu-c-context.md",
    num="2.4.2",
    title="context.Context entegrasyonu — c.Context()",
    level="🟢",
    sure="35 dk",
    prereq="2.4.1",
    nedir="""`c.Context()`, isteğe bağlı Go `context.Context` döndürür; iptal, deadline ve değer taşıma bu kanaldan yapılır.

Fiber v3, stdlib ekosistemiyle (DB, gRPC, HTTP client) uyum için bu köprüyü sağlar.""",
    neden="""Uzun süren işlerde istemci bağlantıyı kestiğinde gereksiz CPU harcamasını önlersin.
Timeout/deadline tek noktadan yönetilir; goroutine leak riski azalır.""",
    nasil="""```go
import (
    "context"
    "time"

    "github.com/gofiber/fiber/v3"
)

app.Get("/slow", func(c fiber.Ctx) error {
    ctx := c.Context()
    select {
    case <-time.After(2 * time.Second):
        return c.SendString("tamam")
    case <-ctx.Done():
        return ctx.Err()
    }
})

// Middleware ile deadline ekleme
app.Use(func(c fiber.Ctx) error {
    ctx, cancel := context.WithTimeout(c.Context(), 3*time.Second)
    defer cancel()
    c.SetContext(ctx)
    return c.Next()
})
```""",
    dene="""1. `/slow` endpoint'ini normal çağır; 200 bekle.
2. İsteği erken iptal et (`curl --max-time 1`); `context canceled` benzeri hata gözlemle.
3. Timeout middleware ile 3 saniyeden uzun handler'da 408/500 davranışını incele.""",
    hatalar=[
        ("`context.Background()` ile DB sorgusu yapmak", "Her zaman `c.Context()` veya türevini kullan"),
        ("Cancel fonksiyonunu defer etmemek", "WithTimeout/WithCancel sonrası `defer cancel()` şart"),
    ],
    quiz=[
        ("`c.Context()` ne sağlar?", "İstek iptali, deadline ve değer taşıma"),
        ("Timeout middleware nereye konmalı?", "Route handler'larından önce, global veya grup seviyesinde"),
    ],
    odev="""DB veya mock sleep çağrısını `c.Context()` ile sarmala; istemci iptalinde işin durduğunu logla.""",
    next_link="04-03-request-okuma-params-allparams-query-queries.md",
    next_title="Ders 2.4.3 — Params, Query okuma",
))

LESSONS.append(dict(
    file="04-03-request-okuma-params-allparams-query-queries.md",
    num="2.4.3",
    title="Request okuma: Params, AllParams, Query, Queries",
    level="🟢",
    sure="30 dk",
    prereq="2.4.2",
    nedir="""Path parametreleri `Params`/`AllParams`, sorgu dizgisi `Query`/`Queries` ile okunur.

| Metod | Kullanım |
|---|---|
| `Params("id")` | Tek route parametresi |
| `AllParams()` | Tüm route parametreleri map |
| `Query("page")` | Tek query değeri |
| `Queries()` | Tüm query çiftleri |
""",
    neden="""REST API'lerde filtreleme, sayfalama ve kaynak kimliği bu okuma katmanına dayanır.
Yanlış kaynaktan okumak (query yerine param) sessiz bug üretir.""",
    nasil="""```go
app.Get("/users/:id/posts/:postId", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "id":      c.Params("id"),
        "postId":  c.Params("postId"),
        "all":     c.AllParams(),
        "page":    c.Query("page", "1"),
        "filters": c.Queries(),
    })
})
```""",
    dene="""```bash
curl "http://localhost:3000/users/42/posts/7?page=2&sort=desc"
```
`AllParams` ve `Queries` çıktısını karşılaştır.""",
    hatalar=[
        ("Query'de varsayılan değer vermemek", "`Query(\"page\", \"1\")` gibi fallback kullan"),
        ("Wildcard route'ta param adını karıştırmak", "Route tanımındaki isimle `Params` anahtarını eşle"),
    ],
    quiz=[
        ("`:id` değeri hangi metodla okunur?", "`c.Params(\"id\")`"),
        ("`Queries()` ne döndürür?", "Tüm query anahtar-değer çiftlerini"),
    ],
    odev="""Sayfalama (`page`, `limit`) ve sıralama (`sort`, `order`) query'lerini okuyup JSON meta objesi dön.""",
    next_link="04-04-headers-getreqheaders-req-res-api.md",
    next_title="Ders 2.4.4 — Headers ve Req/Res API",
))

LESSONS.append(dict(
    file="04-04-headers-getreqheaders-req-res-api.md",
    num="2.4.4",
    title="Headers, GetReqHeaders, Req/Res API",
    level="🟢",
    sure="35 dk",
    prereq="2.4.3",
    nedir="""Fiber v3, header okuma/yazma için hem kısayol hem düşük seviye `Req()`/`Res()` API sunar.

- `Get("Authorization")` — tek header
- `GetReqHeaders()` — istek header map'i
- `c.Req()` / `c.Res()` — fasthttp uyumlu düşük seviye erişim""",
    neden="""Auth, content negotiation ve tracing header'ları bu katmandan geçer.
`Req`/`Res` ile performans kritik path'lerde ince ayar yapılabilir.""",
    nasil="""```go
app.Get("/headers", func(c fiber.Ctx) error {
    auth := c.Get("Authorization")
    reqHeaders := c.GetReqHeaders()

    c.Set("X-Trace-Id", "trace-99")
    c.Res().Header.Set("X-Custom", "fiber-v3")

    return c.JSON(fiber.Map{
        "auth":   auth,
        "accept": reqHeaders["Accept"],
        "trace":  c.GetRespHeader("X-Trace-Id"),
    })
})
```""",
    dene="""```bash
curl -H "Authorization: Bearer test-token" -H "Accept: application/json" http://localhost:3000/headers
```
Yanıt header'larını `-i` ile incele.""",
    hatalar=[
        ("Header adında büyük/küçük harf tutarsızlığı", "HTTP header'ları case-insensitive; Fiber normalize eder"),
        ("`Res()` ile body yazmayı unutmak", "Yüksek seviye `JSON`/`SendString` genelde yeterlidir"),
    ],
    quiz=[
        ("Tek istek header'ı okumak için?", "`c.Get(\"Header-Name\")`"),
        ("`GetReqHeaders()` ne sağlar?", "Tüm istek header'larının map görünümü"),
    ],
    odev="""Correlation-ID middleware yaz: gelen `X-Request-Id` yoksa üret, `c.Set` ile yanıta ekle.""",
    next_link="04-05-body-bodyraw-immutability-kurallari.md",
    next_title="Ders 2.4.5 — Body ve immutability",
))

LESSONS.append(dict(
    file="04-05-body-bodyraw-immutability-kurallari.md",
    num="2.4.5",
    title="Body, BodyRaw — immutability kuralları",
    level="🟢",
    sure="35 dk",
    prereq="2.4.4",
    nedir="""`Body()` ve `BodyRaw()` istek gövdesini döndürür. `Immutable: true` iken Fiber buffer'ı kopyalar; aksi halde referans geçici olabilir.

**Kural:** Handler dışına taşınacak body mutlaka kopyalanmalı veya `Immutable` açık olmalı.""",
    neden="""fasthttp buffer'ları istek sonrası yeniden kullanılır; kopyalamadan saklanan body bozulabilir.
Bu tür bug'lar üretimde nadiren ama çok zor yakalanır.""",
    nasil="""```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo", func(c fiber.Ctx) error {
    raw := c.BodyRaw() // []byte, Immutable açıkken güvenli kopya
    text := string(c.Body())
    return c.JSON(fiber.Map{"len": len(raw), "body": text})
})
```""",
    dene="""1. `Immutable:false` ile body'yi goroutine'e taşı; bozulmayı gözlemle.
2. `Immutable:true` ile aynı testi tekrarla.
3. Büyük body'de bellek farkını not et.""",
    hatalar=[
        ("Body slice'ını global değişkende saklamak", "`Immutable` veya explicit `append([]byte(nil), body...)`"),
        ("JSON parse etmeden string'e çevirmek", "Struct binding için `c.Bind()` tercih et"),
    ],
    quiz=[
        ("Immutable kapalıyken body neden risklidir?", "Buffer istek sonrası yeniden kullanılabilir"),
        ("`BodyRaw()` ne döndürür?", "Ham body byte slice'ı"),
    ],
    odev="""Aynı POST endpoint'ini immutable açık/kapalı benchmark et; doğruluk ve hız notu çıkar.""",
    next_link="04-06-cookies-cookie-clearcookie-expirecookie.md",
    next_title="Ders 2.4.6 — Cookie yönetimi",
))

LESSONS.append(dict(
    file="04-06-cookies-cookie-clearcookie-expirecookie.md",
    num="2.4.6",
    title="Cookies, Cookie, ClearCookie, ExpireCookie",
    level="🟢",
    sure="30 dk",
    prereq="2.4.5",
    nedir="""Cookie okuma `Cookies()`/`Cookie(name)` ile; yazma `Cookie(fiber.Cookie{...})` ile yapılır. `ClearCookie` ve `ExpireCookie` silme/süre doldurma işlemlerini yönetir.""",
    neden="""Oturum, tercih ve CSRF token gibi durumlar cookie üzerinden taşınır.
Yanlış silme stratejisi istemcide hayalet cookie bırakır.""",
    nasil="""```go
app.Get("/login", func(c fiber.Ctx) error {
    c.Cookie(&fiber.Cookie{
        Name:     "session",
        Value:    "abc123",
        HTTPOnly: true,
        Path:     "/",
        MaxAge:   3600,
    })
    return c.SendString("ok")
})

app.Post("/logout", func(c fiber.Ctx) error {
    c.ClearCookie("session")
    // veya: c.ExpireCookie("session")
    return c.SendStatus(204)
})

app.Get("/whoami", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"session": c.Cookies("session")})
})
```""",
    dene="""1. `/login` çağır, cookie'nin Set-Cookie ile geldiğini doğrula.
2. `/whoami` ile değeri oku.
3. `/logout` sonrası cookie'nin silindiğini tarayıcı veya curl jar ile kontrol et.""",
    hatalar=[
        ("Path/Domain uyumsuzluğu ile silme", "Silme cookie'si oluştururken aynı Path/Domain kullan"),
        ("HTTPOnly olmadan session cookie yazmak", "XSS riskini azaltmak için HTTPOnly tercih et"),
    ],
    quiz=[
        ("Session cookie silmek için hangi metodlar?", "`ClearCookie` veya `ExpireCookie`"),
        ("`Cookie()` struct'ında güvenlik alanı?", "`HTTPOnly`, `Secure`, `SameSite`"),
    ],
    odev="""Login/logout akışı kur; cookie MaxAge, Path ve HTTPOnly ayarlarını dokümante et.""",
    next_link="04-07-cookie-chips-partitioned-samesite-secure.md",
    next_title="Ders 2.4.7 — CHIPS ve Partitioned cookie",
))

LESSONS.append(dict(
    file="04-07-cookie-chips-partitioned-samesite-secure.md",
    num="2.4.7",
    title="Cookie: CHIPS, Partitioned, SameSite, Secure",
    level="🟢",
    sure="35 dk",
    prereq="2.4.6",
    nedir="""Modern tarayıcılar üçüncü parti cookie'leri kısıtlar. Fiber v3 `Partitioned` (CHIPS) ve `SameSite`/`Secure` bayraklarını destekler.

| Bayrak | Amaç |
|---|---|
| `Secure` | Yalnızca HTTPS |
| `SameSite` | CSRF azaltma |
| `Partitioned` | CHIPS — iframe/3P izolasyonu |
""",
    neden="""Cross-site embed senaryolarında cookie'nin çalışmaması en sık konfigürasyon hatasıdır.
CHIPS, üçüncü parti bağlamda kontrollü cookie taşımayı mümkün kılar.""",
    nasil="""```go
c.Cookie(&fiber.Cookie{
    Name:        "pref",
    Value:       "dark",
    Secure:      true,
    SameSite:    "Lax",
    Partitioned: true, // CHIPS
    Path:        "/",
})
```""",
    dene="""1. HTTPS olmadan `Secure:true` cookie dene; tarayıcı davranışını gözlemle.
2. `SameSite=Strict` ile cross-site POST'ta cookie gönderilmediğini test et.
3. Partitioned cookie'nin destekleyen tarayıcıda `Partitioned` attribute'unu incele.""",
    hatalar=[
        ("HTTP üzerinde Secure cookie beklemek", "Prod'da TLS zorunlu; dev'de proxy TLS kullan"),
        ("SameSite=None without Secure", "Tarayıcılar None için Secure ister"),
    ],
    quiz=[
        ("CHIPS hangi alanla ayarlanır?", "`Partitioned: true`"),
        ("CSRF için hangi SameSite?", "Genelde `Lax` veya `Strict`"),
    ],
    odev="""Embed senaryosu için Partitioned cookie ve normal cookie'yi yan yana test edip fark tablosu çıkar.""",
    next_link="04-08-generic-helpers-fiber-params-t-fiber-query-t-fiber-get-t-fiber-convert.md",
    next_title="Ders 2.4.8 — Generic helpers",
))

LESSONS.append(dict(
    file="04-08-generic-helpers-fiber-params-t-fiber-query-t-fiber-get-t-fiber-convert.md",
    num="2.4.8",
    title="Generic helpers: fiber.Params[T], fiber.Query[T], fiber.Get[T], fiber.Convert",
    level="🟢",
    sure="35 dk",
    prereq="2.4.7",
    nedir="""Fiber v3 generic yardımcılarla string parse tekrarını azaltır: `Params[T]`, `Query[T]`, `Get[T]` header okur, `Convert` tip dönüşümü yapar.""",
    neden="""Manuel `strconv.Atoi` her handler'da hata üretir; generic API tutarlı parse + zero value davranışı sunar.""",
    nasil="""```go
app.Get("/items/:id", func(c fiber.Ctx) error {
    id, err := fiber.Params[int](c, "id")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "gecersiz id")
    }
    page := fiber.Query[int](c, "page", 1)
    limit := fiber.Query[int](c, "limit", 20)
    return c.JSON(fiber.Map{"id": id, "page": page, "limit": limit})
})

// Convert örneği
n, err := fiber.Convert[int]("42")
```""",
    dene="""```bash
curl http://localhost:3000/items/abc   # 400
curl http://localhost:3000/items/5?page=2
```""",
    hatalar=[
        ("Parse hatasını yok saymak", "`Params[T]` error dönüşünü kontrol et"),
        ("Varsayılan query için manuel if zinciri", "`Query[T](c, \"page\", 1)` kullan"),
    ],
    quiz=[
        ("Route param int parse?", "`fiber.Params[int](c, \"id\")`"),
        ("`Convert` ne yapar?", "String'den hedef tipe güvenli dönüşüm"),
    ],
    odev="""UUID constraint'li route'ta `Params[string]` yerine custom validation ekle; hatalı UUID'de 400 dön.""",
    next_link="04-09-fiber-locals-t-tip-guvenli-locals.md",
    next_title="Ders 2.4.9 — fiber.Locals[T]",
))

LESSONS.append(dict(
    file="04-09-fiber-locals-t-tip-guvenli-locals.md",
    num="2.4.9",
    title="fiber.Locals[T] — tip güvenli locals",
    level="🟢",
    sure="30 dk",
    prereq="2.4.8",
    nedir="""`c.Locals(key, val)` istek kapsamında veri taşır. `fiber.Locals[T](c, key)` generic okuma ile tip assertion hatasını azaltır.""",
    neden="""Middleware → handler veri aktarımında `any` + type assertion kırılganlık yaratır.
Generic locals okuma compile-time hedef tipi netleştirir.""",
    nasil="""```go
type User struct{ ID int; Role string }

app.Use(func(c fiber.Ctx) error {
    c.Locals("user", User{ID: 1, Role: "admin"})
    return c.Next()
})

app.Get("/me", func(c fiber.Ctx) error {
    user, ok := fiber.Locals[User](c, "user")
    if !ok {
        return fiber.NewError(fiber.StatusUnauthorized, "oturum yok")
    }
    return c.JSON(user)
})
```""",
    dene="""Middleware olmadan `/me` çağır → 401. Middleware ile → user JSON.""",
    hatalar=[
        ("Locals anahtarını string sabit yerine dağınık kullanmak", "Merkezi const key tanımla"),
        ("Pointer yerine value kopyalayıp beklenmedik mutate", "Gerekirse pointer locals kullan"),
    ],
    quiz=[
        ("Locals ne kadar yaşar?", "Tek HTTP isteği boyunca"),
        ("Generic okuma avantajı?", "Tip güvenli, assertion azaltır"),
    ],
    odev="""Auth middleware `Locals[User]` set etsin; role bazlı `/admin` route'u yaz.""",
    next_link="04-10-response-sendstring-sendbytes-json-xml-cbor-msgpack.md",
    next_title="Ders 2.4.10 — Response formatları",
))

LESSONS.append(dict(
    file="04-10-response-sendstring-sendbytes-json-xml-cbor-msgpack.md",
    num="2.4.10",
    title="Response: SendString, SendBytes, JSON, XML, CBOR, MsgPack",
    level="🟢",
    sure="35 dk",
    prereq="2.4.9",
    nedir="""Fiber v3 çoklu serialization formatını destekler: düz metin, JSON, XML, CBOR ve MsgPack.

| Metod | Content-Type |
|---|---|
| `SendString` / `SendBytes` | text/plain veya custom |
| `JSON` | application/json |
| `XML` | application/xml |
| `CBOR` / `MsgPack` | binary formatlar |
""",
    neden="""Mobil/IoT istemcilerde bant genişliği için CBOR/MsgPack tercih edilebilir.
Doğru format seçimi latency ve payload boyutunu doğrudan etkiler.""",
    nasil="""```go
type Product struct {
    ID   int    `json:"id" cbor:"id" msgpack:"id"`
    Name string `json:"name" cbor:"name" msgpack:"name"`
}

app.Get("/products/1/json", func(c fiber.Ctx) error {
    return c.JSON(Product{ID: 1, Name: "Kalem"})
})

app.Get("/products/1/cbor", func(c fiber.Ctx) error {
    return c.CBOR(Product{ID: 1, Name: "Kalem"})
})

app.Get("/products/1/msgpack", func(c fiber.Ctx) error {
    return c.MsgPack(Product{ID: 1, Name: "Kalem"})
})
```""",
    dene="""Aynı struct için JSON, CBOR, MsgPack endpoint'lerini çağır; body boyutunu karşılaştır.""",
    hatalar=[
        ("XML struct tag unutmak", "XML için `xml:\"field\"` tag ekle"),
        ("Binary formatı tarayıcıda JSON sanmak", "Accept/Content-Type ile format seç"),
    ],
    quiz=[
        ("CBOR ne zaman mantıklı?", "Küçük binary payload, düşük overhead gerektiğinde"),
        ("`SendBytes` ne için?", "Ham byte yanıt (dosya parçası, protobuf vb.)"),
    ],
    odev="""Tek handler'da `Accept` header'a göre JSON veya MsgPack dön (content negotiation).""",
    next_link="04-11-status-format-type-set-append.md",
    next_title="Ders 2.4.11 — Status, Format, Type",
))

LESSONS.append(dict(
    file="04-11-status-format-type-set-append.md",
    num="2.4.11",
    title="Status, Format, Type, Set, Append",
    level="🟢",
    sure="30 dk",
    prereq="2.4.10",
    nedir="""Yanıt metadata'sı `Status`, `Type`, `Set`, `Append` ile yönetilir. `Format` Accept header'a göre otomatik format seçebilir.""",
    neden="""Doğru status code REST sözleşmesinin parçasıdır.
Header manipülasyonu cache, CORS ve güvenlik politikalarına bağlanır.""",
    nasil="""```go
app.Get("/created", func(c fiber.Ctx) error {
    c.Status(fiber.StatusCreated)
    c.Set("Location", "/resources/99")
    c.Append("Vary", "Accept")
    c.Type("json")
    return c.JSON(fiber.Map{"id": 99})
})

app.Get("/multi-vary", func(c fiber.Ctx) error {
    c.Append("Vary", "Accept-Encoding")
    c.Append("Vary", "Accept-Language")
    return c.SendString("ok")
})
```""",
    dene="""`-i` ile `/created` çağır; 201, Location ve Content-Type header'larını doğrula.""",
    hatalar=[
        ("Status set etmeden hata body göndermek", "Önce `c.Status(4xx/5xx)` sonra body"),
        ("`Set` yerine duplicate header için Append unutmak", "Çoklu Vary için `Append` kullan"),
    ],
    quiz=[
        ("201 Created ile hangi header yaygın?", "`Location`"),
        ("`Append` ne zaman?", "Aynı header'a birden fazla değer eklerken"),
    ],
    odev="""REST CRUD için status code tablosu (200/201/204/400/404) ve her biri için mini handler yaz.""",
    next_link="04-12-accept-accepts-acceptslanguages-acceptscharsets-acceptsencodings.md",
    next_title="Ders 2.4.12 — Accept negotiation",
))

LESSONS.append(dict(
    file="04-12-accept-accepts-acceptslanguages-acceptscharsets-acceptsencodings.md",
    num="2.4.12",
    title="Accept, Accepts, AcceptsLanguages, AcceptsCharsets, AcceptsEncodings",
    level="🟢",
    sure="35 dk",
    prereq="2.4.11",
    nedir="""Content negotiation: istemcinin kabul ettiği format, dil, charset ve encoding Fiber'ın `Accept*` ailesiyle okunur.""",
    neden="""Çok dilli API ve sıkıştırma middleware'i Accept bilgisine dayanır.
Yanlış negotiation gereksiz serialize maliyeti yaratır.""",
    nasil="""```go
app.Get("/negotiate", func(c fiber.Ctx) error {
    switch c.Accepts("json", "xml", "html") {
    case "json":
        return c.JSON(fiber.Map{"lang": c.AcceptsLanguages("tr", "en")})
    case "xml":
        return c.XML(fiber.Map{"lang": "tr"})
    default:
        return c.Status(fiber.StatusNotAcceptable).SendString("desteklenmiyor")
    }
})

app.Get("/encoding", func(c fiber.Ctx) error {
    enc := c.AcceptsEncodings("gzip", "deflate", "br")
    return c.JSON(fiber.Map{"encoding": enc})
})
```""",
    dene="""```bash
curl -H "Accept: application/xml" http://localhost:3000/negotiate
curl -H "Accept-Language: tr" http://localhost:3000/negotiate
```""",
    hatalar=[
        ("Accepts dönüşünü kontrol etmemek", "Boş string = eşleşme yok, fallback planla"),
        ("Charset varsayımı yapmak", "`AcceptsCharsets` ile UTF-8 desteğini doğrula"),
    ],
    quiz=[
        ("Format seçimi hangi metod?", "`Accepts(\"json\", \"xml\")`"),
        ("406 ne zaman?", "Hiçbir Accept türü eşleşmediğinde"),
    ],
    odev="""TR/EN mesaj dönen endpoint yaz; Accept-Language'a göre metin seç.""",
    next_link="04-13-attachment-download-dosya-indirme.md",
    next_title="Ders 2.4.13 — Attachment ve Download",
))

LESSONS.append(dict(
    file="04-13-attachment-download-dosya-indirme.md",
    num="2.4.13",
    title="Attachment, Download — dosya indirme",
    level="🟢",
    sure="30 dk",
    prereq="2.4.12",
    nedir="""`Attachment` dosyayı inline/attachment header ile sunar; `Download` indirme dialogunu tetikler.""",
    neden="""Rapor, fatura, export gibi çıktılarda doğru Content-Disposition istemci davranışını belirler.""",
    nasil="""```go
app.Get("/report.pdf", func(c fiber.Ctx) error {
    return c.Download("./files/report.pdf", "rapor-2026.pdf")
})

app.Get("/inline.png", func(c fiber.Ctx) error {
    return c.SendFile("./assets/logo.png", fiber.SendFile{
        ContentDisposition: "inline",
    })
})
```""",
    dene="""Download endpoint'inde `Content-Disposition: attachment` header'ını doğrula.""",
    hatalar=[
        ("Dosya yolunu kullanıcı girdisinden almak", "Path traversal riski — whitelist kullan"),
        ("Büyük dosyada tümünü belleğe yüklemek", "`SendFile` streaming tercih et"),
    ],
    quiz=[
        ("Download vs inline farkı?", "Download attachment; inline tarayıcıda gösterir"),
        ("Güvenli dosya sunumu kuralı?", "Kullanıcı path'ini doğrudan birleştirme"),
    ],
    odev="""UUID ile erişilen güvenli indirme endpoint'i yaz; geçersiz ID'de 404.""",
    next_link="04-14-sendfile-byte-range-guvenli-dosya-sunumu.md",
    next_title="Ders 2.4.14 — SendFile ve byte-range",
))

LESSONS.append(dict(
    file="04-14-sendfile-byte-range-guvenli-dosya-sunumu.md",
    num="2.4.14",
    title="SendFile — byte-range, güvenli dosya sunumu",
    level="🟢",
    sure="35 dk",
    prereq="2.4.13",
    nedir="""`SendFile` statik dosyayı verimli sunar; HTTP Range (206 Partial Content) desteği video/ses seek için kritiktir.""",
    neden="""Büyük medya dosyalarında tam indirme gereksiz bant genişliği harcar.
Byte-range olmadan video player seek yapamaz.""",
    nasil="""```go
app.Get("/media/*", func(c fiber.Ctx) error {
    path := c.Params("*")
    safe := filepath.Clean(filepath.Join("./public", path))
    if !strings.HasPrefix(safe, filepath.Clean("./public")) {
        return fiber.NewError(fiber.StatusForbidden, "gecersiz path")
    }
    return c.SendFile(safe, fiber.SendFile{
        Compress: true,
    })
})
```""",
    dene="""```bash
curl -H "Range: bytes=0-99" -i http://localhost:3000/media/sample.mp4
```
206 ve Content-Range header'ını kontrol et.""",
    hatalar=[
        ("Path traversal koruması olmadan SendFile", "Join + prefix kontrolü şart"),
        ("Compress'i zaten sıkıştırılmış dosyada açmak", "Gereksiz CPU — dosya tipine göre karar ver"),
    ],
    quiz=[
        ("206 status ne anlama gelir?", "Partial Content — range isteği karşılandı"),
        ("SendFile neden hızlı?", "Kernel sendfile benzeri zero-copy yolları kullanabilir"),
    ],
    odev="""Güvenli static file server yaz; Range, Compress ve cache header'larını test et.""",
    next_link="04-15-sendstream-sendstreamwriter-buffered-streaming.md",
    next_title="Ders 2.4.15 — SendStream",
))

LESSONS.append(dict(
    file="04-15-sendstream-sendstreamwriter-buffered-streaming.md",
    num="2.4.15",
    title="SendStream, SendStreamWriter, buffered streaming",
    level="🟡",
    sure="40 dk",
    prereq="2.4.14",
    nedir="""Büyük veya sürekli üretilen yanıtlar `SendStream` ve `SendStreamWriter` ile parça parça yazılır; buffered streaming bellek baskısını azaltır.""",
    neden="""Tüm response'u bellekte biriktirmek OOM riski taşır.
Log tail, CSV export, AI token stream gibi senaryolar streaming gerektirir.""",
    nasil="""```go
app.Get("/stream", func(c fiber.Ctx) error {
    return c.SendStreamWriter(func(w *bufio.Writer) {
        for i := 0; i < 5; i++ {
            fmt.Fprintf(w, "chunk-%d\\n", i)
            w.Flush()
            time.Sleep(200 * time.Millisecond)
        }
    })
})

app.Get("/reader", func(c fiber.Ctx) error {
    r := strings.NewReader("uzun icerik...")
    return c.SendStream(r)
})
```""",
    dene="""`/stream` çağrısında chunk'ların gecikmeli geldiğini `curl -N` ile gözlemle.""",
    hatalar=[
        ("Flush etmeden buffer'da tutmak", "Gerçek zamanlı akış için periyodik flush"),
        ("Stream bitmeden handler return etmemek", "Writer callback tamamlanana kadar bekle"),
    ],
    quiz=[
        ("SendStream ne zaman?", "io.Reader kaynağından doğrudan aktarım"),
        ("SendStreamWriter avantajı?", "Buffered kontrollü yazım ve flush"),
    ],
    odev="""10.000 satırlık CSV'yi SendStreamWriter ile üret; bellek profilini not al.""",
    next_link="04-16-sendearlyhints-http-103.md",
    next_title="Ders 2.4.16 — SendEarlyHints",
))

LESSONS.append(dict(
    file="04-16-sendearlyhints-http-103.md",
    num="2.4.16",
    title="SendEarlyHints (HTTP 103)",
    level="🟡",
    sure="35 dk",
    prereq="2.4.15",
    nedir="""HTTP 103 Early Hints, ana yanıt gelmeden tarayıcıya preload ipuçları gönderir. Fiber v3 `SendEarlyHints` ile Link header'ları erken iletir.""",
    neden="""Font, CSS, kritik JS gibi kaynakların erken keşfi LCP metriklerini iyileştirebilir.
CDN + HTTP/2 ortamında fark daha belirgin olur.""",
    nasil="""```go
app.Get("/page", func(c fiber.Ctx) error {
    if err := c.SendEarlyHints([]string{
        "</static/app.css>; rel=preload; as=style",
        "</static/app.js>; rel=preload; as=script",
    }); err != nil {
        return err
    }
    time.Sleep(500 * time.Millisecond) // simule agir is
    return c.SendString("<html>...</html>")
})
```""",
    dene="""HTTP/2 destekleyen reverse proxy arkasında 103 yanıtını gözlemle; destek yoksa graceful fallback not al.""",
    hatalar=[
        ("Early hints olmadan preload Link'i ana yanıtta bırakmak", "Kritik kaynaklar için 103 değerlendir"),
        ("Her istekte hints göndermek", "Yalnızca HTML sayfa route'larında kullan"),
    ],
    quiz=[
        ("103 status ne sağlar?", "Erken Link/preload ipuçları"),
        ("SendEarlyHints parametresi?", "Link header satırları slice'ı"),
    ],
    odev="""Static asset'li basit HTML sayfasında Early Hints aç/kapa waterfall karşılaştırması yap.""",
    next_link="04-17-redirect-yeni-redirect-api.md",
    next_title="Ders 2.4.17 — Redirect API",
))

LESSONS.append(dict(
    file="04-17-redirect-yeni-redirect-api.md",
    num="2.4.17",
    title="Redirect — yeni redirect API",
    level="🟢",
    sure="30 dk",
    prereq="2.4.16",
    nedir="""Fiber v3 redirect API'si `Redirect().To()`, status seçimi ve relative/absolute URL kurallarını netleştirir.""",
    neden="""302/301/307/308 semantiği SEO ve form POST davranışını etkiler.
Eski string-only redirect API'si migration'da karışıklık yaratıyordu.""",
    nasil="""```go
app.Get("/old-path", func(c fiber.Ctx) error {
    return c.Redirect().Status(fiber.StatusMovedPermanently).To("/new-path")
})

app.Get("/external", func(c fiber.Ctx) error {
    return c.Redirect().To("https://gofiber.io")
})

app.Post("/submit", func(c fiber.Ctx) error {
    // POST sonrasi 303 See Other
    return c.Redirect().Status(fiber.StatusSeeOther).To("/thanks")
})
```""",
    dene="""```bash
curl -I http://localhost:3000/old-path
curl -I http://localhost:3000/external
```
Location ve status kodlarını karşılaştır.""",
    hatalar=[
        ("POST redirect'te 302 kullanmak", "303 veya 307/308 ihtiyaca göre seç"),
        ("Open redirect — kullanıcı URL'sine yönlendirme", "Whitelist domain kontrolü ekle"),
    ],
    quiz=[
        ("Kalıcı taşınma hangi status?", "301 Moved Permanently"),
        ("303 ne zaman?", "POST sonrası GET ile sonuç sayfasına gitmek için"),
    ],
    odev="""Legacy URL map'i ile 301 redirect tablosu kur; en az 5 eski path yönlendir.""",
    next_link="04-18-locals-getrespheader-set-vary.md",
    next_title="Ders 2.4.18 — Locals ve Vary",
))

LESSONS.append(dict(
    file="04-18-locals-getrespheader-set-vary.md",
    num="2.4.18",
    title="Locals / GetRespHeader / Set / Vary",
    level="🟢",
    sure="30 dk",
    prereq="2.4.17",
    nedir="""Yanıt header okuma `GetRespHeader`, yazma `Set`/`Append`, cache varyasyonu `Vary` ile yönetilir. Locals istek içi metadata taşır.""",
    neden="""Middleware zincirinde auth, locale, trace ID gibi veriler Locals ile taşınır.
CDN cache için doğru `Vary` header'ı stale içerik hatasını önler.""",
    nasil="""```go
app.Use(func(c fiber.Ctx) error {
    c.Locals("locale", "tr")
    return c.Next()
})

app.Get("/i18n", func(c fiber.Ctx) error {
    c.Vary("Accept-Language")
    loc, _ := fiber.Locals[string](c, "locale")
    c.Set("Content-Language", loc)
    return c.JSON(fiber.Map{
        "locale": loc,
        "vary":   c.GetRespHeader("Vary"),
    })
})
```""",
    dene="""Farklı Accept-Language ile çağır; Vary header'ının set edildiğini doğrula.""",
    hatalar=[
        ("Vary eksikliği ile format negotiation", "Accept/Accept-Language değişiyorsa Vary ekle"),
        ("Locals'ı response sonrası okumak", "Handler içinde, response yazmadan önce kullan"),
    ],
    quiz=[
        ("GetRespHeader ne için?", "Yazılmış yanıt header'ını okumak"),
        ("Vary header amacı?", "Cache'in hangi request header'lara duyarlı olduğunu belirtmek"),
    ],
    odev="""Compress + JSON/XML negotiation middleware yaz; gerekli Vary değerlerini listele.""",
    next_link="04-19-fullpath-route-originalurl-baseurl.md",
    next_title="Ders 2.4.19 — FullPath ve BaseURL",
))

LESSONS.append(dict(
    file="04-19-fullpath-route-originalurl-baseurl.md",
    num="2.4.19",
    title="FullPath, Route, OriginalURL, BaseURL",
    level="🟢",
    sure="35 dk",
    prereq="2.4.18",
    nedir="""URL introspection: `FullPath()` eşleşen route pattern, `Route()` metadata, `OriginalURL()` proxy öncesi URL, `BaseURL()` scheme+host tabanı.""",
    neden="""Pagination link, canonical URL ve audit log üretiminde doğru base URL şarttır.
Reverse proxy arkasında OriginalURL/BaseURL farkını bilmek 404 link üretimini önler.""",
    nasil="""```go
app.Get("/api/v1/users/:id", func(c fiber.Ctx) error {
    route := c.Route()
    return c.JSON(fiber.Map{
        "fullPath":    c.FullPath(),
        "originalURL": c.OriginalURL(),
        "baseURL":     c.BaseURL(),
        "routeName":   route.Name,
        "path":        route.Path,
    })
})
```""",
    dene="""Proxy header (`X-Forwarded-Host`, `X-Forwarded-Proto`) ile BaseURL davranışını test et.""",
    hatalar=[
        ("Hard-coded http://localhost link üretmek", "`BaseURL()` + path birleştir"),
        ("FullPath ile gerçek path'i karıştırmak", "FullPath pattern (`:id`), Path gerçek değer"),
    ],
    quiz=[
        ("Named route URL üretiminde hangi API?", "`Route()` + `route.URL(params)`"),
        ("OriginalURL ne zaman farklı?", "Reverse proxy path rewrite kullanıldığında"),
    ],
    odev="""Sayfalama meta'sında `BaseURL()` ile next/prev link üreten handler yaz.""",
    next_link="04-20-overrideparam-parametre-gecersiz-kilma.md",
    next_title="Ders 2.4.20 — OverrideParam",
))

LESSONS.append(dict(
    file="04-20-overrideparam-parametre-gecersiz-kilma.md",
    num="2.4.20",
    title="OverrideParam — parametre geçersiz kılma",
    level="🟢",
    sure="30 dk",
    prereq="2.4.19",
    nedir="""`OverrideParam`, route'tan gelen parametreyi handler içinde geçici olarak değiştirmeni sağlar; downstream handler/middleware aynı istekte yeni değeri görür.""",
    neden="""Alias route, legacy ID mapping ve internal rewrite senaryolarında temiz çözüm sunar.
Global değişken veya request mutasyonu yerine resmi API kullanılır.""",
    nasil="""```go
app.Get("/users/:id", func(c fiber.Ctx) error {
    if c.Params("id") == "me" {
        c.OverrideParam("id", "42") // oturumdaki gercek kullanici
    }
    return c.JSON(fiber.Map{"effective_id": c.Params("id")})
})
```""",
    dene="""`/users/me` ve `/users/7` çağrılarını karşılaştır; override sonrası Params değerini doğrula.""",
    hatalar=[
        ("Override'ı response sonrası çağırmak", "Handler başında, okumadan önce uygula"),
        ("Güvenlik kontrolünü atlayarak me→başka ID map", "Yetki doğrulaması şart"),
    ],
    quiz=[
        ("OverrideParam ne yapar?", "Route param değerini istek içinde değiştirir"),
        ("`/users/me` pattern'i için tipik kullanım?", "me → gerçek user ID"),
    ],
    odev="""Legacy numeric ID'yi UUID'ye map eden middleware + OverrideParam kombinasyonu yaz.""",
    next_link="04-21-getbytes-getstring-immutable-buffer-yardimcilari.md",
    next_title="Ders 2.4.21 — GetBytes/GetString",
))

LESSONS.append(dict(
    file="04-21-getbytes-getstring-immutable-buffer-yardimcilari.md",
    num="2.4.21",
    title="GetBytes / GetString — immutable buffer yardımcıları",
    level="🟡",
    sure="35 dk",
    prereq="2.4.20",
    nedir="""v3'te `GetBytes` ve `GetString` **App seviyesinde** yardımcıdır: `c.App().GetString()` / `c.App().GetBytes()`. `Immutable: true` iken request/response buffer referansı varsa güvenli kopya üretir; değilse zero-copy dönebilir.

v2'deki global `fiber.GetString` kaldırıldı; yerine App helper + `utils` paketi kullanılır.""",
    neden="""Handler dışına (goroutine, cache key) body/param taşırken buffer invalidation riskini yönetir.
Immutable kapalıyken bile App helper ne zaman kopyalayacağını bilir.""",
    nasil="""```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/save", func(c fiber.Ctx) error {
    // Buffer'dan koparilmis guvenli kopyalar
    bodyCopy := c.App().GetBytes(c.Body())
    idCopy := c.App().GetString(c.Params("id"))

    go func() {
        // async islem — kopyalar guvenli
        _ = processAsync(idCopy, bodyCopy)
    }()

    return c.SendStatus(202)
})
```""",
    dene="""1. `Immutable:true` ile body'yi goroutine'e taşı; bozulma olmadığını doğrula.
2. `Immutable:false` ile aynı test; App helper'ın kopyalama davranışını logla.""",
    hatalar=[
        ("v2 `fiber.GetString` import etmek", "v3'te `c.App().GetString` kullan"),
        ("Immutable açıkken maliyeti yok saymak", "Her kopyanın allocation maliyeti vardır"),
    ],
    quiz=[
        ("GetString nereden çağrılır?", "`c.App().GetString(...)`"),
        ("Immutable ne zaman şart?", "Veriyi handler ömrü dışına taşırken"),
    ],
    odev="""Benchmark: raw `string(c.Body())` vs `c.App().GetBytes` — immutable açık/kapalı karşılaştır.""",
    next_link="04-22-deger-gizleme-redact-hassas-veri-maskeleme.md",
    next_title="Ders 2.4.22 — Değer gizleme (redact)",
))

LESSONS.append(dict(
    file="04-22-deger-gizleme-redact-hassas-veri-maskeleme.md",
    num="2.4.22",
    title="Değer gizleme (redact) — hassas veri maskeleme",
    level="🟡",
    sure="35 dk",
    prereq="2.4.21",
    nedir="""Fiber v3 varsayılan olarak log ve hata mesajlarında hassas değerleri (token, key, origin) **redact** eder. Middleware ve client config'inde `DisableValueRedaction: true` ile ham değer gösterilebilir — yalnızca debug için.

Etkilenen alanlar: Cache, CORS, CSRF, Idempotency, Limiter, HTTP client vb.""",
    neden="""Production log'larında API key sızıntısı ciddi güvenlik olayıdır.
Redaction varsayılan güvenli; troubleshooting'de kontrollü opt-out gerekir.""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/limiter"
)

// Guvenli varsayilan — redaction acik
app.Use(limiter.New())

// YALNIZCA yerel debug icin
app.Use(limiter.New(limiter.Config{
    DisableValueRedaction: true,
}))

// HTTP client
cc := client.New(client.Config{
    DisableValueRedaction: true, // debug — prod'da false birak
})
```""",
    dene="""1. Limiter key hatasını normal modda logla — değer maskeli mi?
2. `DisableValueRedaction:true` ile aynı hatayı tekrarla — farkı not et.
3. Prod config'de flag'in kapalı olduğunu doğrula.""",
    hatalar=[
        ("Prod'da DisableValueRedaction açık bırakmak", "Yalnızca geçici debug'ta aç, commit etme"),
        ("Redact'in güvenlik yerine geçtiğini sanmak", "Hassas veriyi log'a hiç yazmamaya çalış"),
    ],
    quiz=[
        ("DisableValueRedaction default değeri?", "false — redaction açık"),
        ("Redact ne zaman kapatılır?", "Yalnızca kontrollü troubleshooting sırasında"),
    ],
    odev="""Limiter + CSRF middleware'lerinde redact davranışını test eden mini integration test yaz.""",
    next_link="04-23-drop-sessiz-baglanti-kapatma.md",
    next_title="Ders 2.4.23 — Drop()",
))

LESSONS.append(dict(
    file="04-23-drop-sessiz-baglanti-kapatma.md",
    num="2.4.23",
    title="Drop() — sessiz bağlantı kapatma",
    level="🟡",
    sure="30 dk",
    prereq="2.4.22",
    nedir="""`Drop()` istemci bağlantısını yanıt göndermeden sessizce kapatır. Slowloris, bot filtreleme veya erken abort senaryolarında kullanılır.""",
    neden="""Kaynak tüketen kötü niyetli bağlantılara minimal maliyetle son verilir.
Normal 4xx/5xx yerine sessiz drop bazen tercih edilir.""",
    nasil="""```go
app.Use(func(c fiber.Ctx) error {
    if c.Get("User-Agent") == "" {
        _ = c.Drop()
        return nil
    }
    return c.Next()
})

app.Get("/expensive", func(c fiber.Ctx) error {
    if !isAllowed(c.IP()) {
        return c.Drop()
    }
    return c.SendString("ok")
})
```""",
    dene="""User-Agent'sız istek at; bağlantının aniden kapandığını curl verbose ile gözlemle.""",
    hatalar=[
        ("Her hatada Drop kullanmak", "API client'lar için anlamlı HTTP status tercih et"),
        ("Drop sonrası hâlâ response yazmaya çalışmak", "Drop'tan sonra handler'dan çık"),
    ],
    quiz=[
        ("Drop ne yapar?", "Bağlantıyı yanıt göndermeden kapatır"),
        ("Ne zaman tercih edilir?", "Bot/abuse filtreleme, erken abort"),
    ],
    odev="""Rate limit aşımında Drop vs 429 karşılaştırması yap; hangi senaryoda hangisi uygun not al.""",
    next_link="04-24-end-yaniti-sonlandir.md",
    next_title="Ders 2.4.24 — End()",
))

LESSONS.append(dict(
    file="04-24-end-yaniti-sonlandir.md",
    num="2.4.24",
    title="End() — yanıtı sonlandır",
    level="🟡",
    sure="30 dk",
    prereq="2.4.23",
    nedir="""`End()` yanıt gövdesini keser ve bağlantıyı sonlandırır; streaming veya kısmi yanıt senaryolarında kontrollü bitiş sağlar.""",
    neden="""Middleware zincirinde erken çıkış veya stream abort için net API gerekir.
Yanlış kullanım eksik/bozuk yanıt üretebilir.""",
    nasil="""```go
app.Get("/partial", func(c fiber.Ctx) error {
    _, _ = c.WriteString("baslangic...")
    if shouldAbort(c) {
        return c.End()
    }
    _, _ = c.WriteString("devam")
    return nil
})
```""",
    dene="""Abort koşulunda yanıtın kesildiğini ve sonraki Write'ın etkisiz kaldığını test et.""",
    hatalar=[
        ("End sonrası Next çağırmak", "End'den sonra zinciri devam ettirme"),
        ("End ile Drop'u karıştırmak", "End yanıt başlamışsa; Drop sessiz kapatma"),
    ],
    quiz=[
        ("End ne zaman?", "Yanıt yazımını erken kesmek gerektiğinde"),
        ("Drop farkı?", "Drop genelde yanıtsız kapatma"),
    ],
    odev="""Streaming endpoint'te client disconnect simüle et; End veya context cancel ile temiz kapanış sağla.""",
    next_link="04-25-newwithcustomctx-ozel-context-sinifi.md",
    next_title="Ders 2.4.25 — NewWithCustomCtx",
))

LESSONS.append(dict(
    file="04-25-newwithcustomctx-ozel-context-sinifi.md",
    num="2.4.25",
    title="NewWithCustomCtx — özel context sınıfı",
    level="🟡",
    sure="45 dk",
    prereq="2.4.24",
    nedir="""`fiber.NewWithCustomCtx` ile kendi `Ctx` implementasyonunu kullanırsın; ek alan/metod ekleyerek domain-specific API oluşturabilirsin.""",
    neden="""Büyük projelerde tekrar eden helper'ları custom Ctx'e taşımak okunabilirliği artırır.
Test double ve mock Ctx ile birim test kolaylaşır.""",
    nasil="""```go
type AppCtx struct {
    fiber.DefaultCtx
    Tenant string
}

func (c *AppCtx) TenantID() string { return c.Tenant }

func newAppCtx(app *fiber.App) fiber.Ctx {
    return &AppCtx{DefaultCtx: *fiber.NewDefaultCtx(app)}
}

func main() {
    app := fiber.NewWithCustomCtx(newAppCtx)
    app.Use(func(c fiber.Ctx) error {
        if ac, ok := c.(*AppCtx); ok {
            ac.Tenant = c.Get("X-Tenant")
        }
        return c.Next()
    })
    app.Get("/tenant", func(c fiber.Ctx) error {
        ac := c.(*AppCtx)
        return c.JSON(fiber.Map{"tenant": ac.TenantID()})
    })
    app.Listen(":3000")
}
```""",
    dene="""`X-Tenant` header'ı ile `/tenant` çağır; custom metodun döndüğünü doğrula.""",
    hatalar=[
        ("Type assertion panik riskini yok saymak", "Ok form veya interface helper kullan"),
        ("DefaultCtx embed etmemek", "Tüm fiber.Ctx metodları için embed gerekli"),
    ],
    quiz=[
        ("NewWithCustomCtx ne alır?", "Custom Ctx factory fonksiyonu"),
        ("Neden embed DefaultCtx?", "Standart API'yi yeniden yazmamak için"),
    ],
    odev="""Custom Ctx'e `User()` ve `RequestID()` helper'ları ekle; middleware ile doldur.""",
    next_link="04-26-is-ip-ips-hostname-protocol-secure-xhr.md",
    next_title="Ders 2.4.26 — IP ve protokol bilgisi",
))

LESSONS.append(dict(
    file="04-26-is-ip-ips-hostname-protocol-secure-xhr.md",
    num="2.4.26",
    title="Is, Ip, IPs, Hostname, Protocol, Secure, XHR",
    level="🟡",
    sure="35 dk",
    prereq="2.4.25",
    nedir="""İstek meta bilgisi: `IP()`/`IPs()` istemci adresi, `Hostname()` host, `Protocol()` http/https, `Secure()` TLS, `XHR()` Ajax isteği, `Is()` content-type/method kontrolü.""",
    neden="""Rate limit, audit log ve güvenlik kuralları bu alanlara dayanır.
Proxy arkasında `IPs()` zinciri doğru yorumlanmalıdır.""",
    nasil="""```go
app.Get("/meta", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "ip":       c.IP(),
        "ips":      c.IPs(),
        "host":     c.Hostname(),
        "proto":    c.Protocol(),
        "secure":   c.Secure(),
        "xhr":      c.XHR(),
        "isJson":   c.Is("json"),
        "isPost":   c.Is("POST"),
    })
})
```""",
    dene="""HTTPS, X-Forwarded-For ve X-Requested-With header'ları ile davranışı test et.""",
    hatalar=[
        ("IP'yi spoof edilebilir header'dan körü körüne almak", "Trusted proxy config kullan"),
        ("Secure() false iken cookie Secure beklemek", "TLS termination katmanını hesaba kat"),
    ],
    quiz=[
        ("XHR ne tespit eder?", "Ajax/fetch benzeri istek"),
        ("IPs() ne sağlar?", "Proxy zincirindeki IP listesi"),
    ],
    odev="""Trusted proxy listesi ile gerçek client IP çıkaran middleware yaz.""",
    next_link="04-27-fresh-stale-etag-onbellek-kontrolu.md",
    next_title="Ders 2.4.27 — Fresh, Stale, ETag",
))

LESSONS.append(dict(
    file="04-27-fresh-stale-etag-onbellek-kontrolu.md",
    num="2.4.27",
    title="Fresh, Stale, ETag — önbellek kontrolü",
    level="🟡",
    sure="40 dk",
    prereq="2.4.26",
    nedir="""HTTP conditional request: `Fresh()`/`Stale()` cache durumu, `ETag()` entity tag üretir. `If-None-Match` ile 304 Not Modified dönebilirsin.""",
    neden="""Statik ve yarı-statik içerikte bant genişliği tasarrufu sağlar.
CDN/browser cache ile uyumlu API tasarımı için şarttır.""",
    nasil="""```go
app.Get("/asset", func(c fiber.Ctx) error {
    body := []byte("sabit-icerik-v1")
    etag := c.ETag(body)

    if c.Fresh() {
        return c.SendStatus(fiber.StatusNotModified)
    }

    c.Set("ETag", etag)
    c.Set("Cache-Control", "public, max-age=60")
    return c.Send(body)
})
```""",
    dene="""1. İlk istek → 200 + ETag.
2. `If-None-Match` ile ikinci istek → 304.""",
    hatalar=[
        ("ETag üretmeden Fresh kontrolü", "Önce ETag/Last-Modified set et"),
        ("Dinamik kişisel veride agresif public cache", "Cache-Control: private veya no-store"),
    ],
    quiz=[
        ("304 ne zaman?", "İçerik değişmemişse If-None-Match eşleşince"),
        ("Stale ne anlama gelir?", "Önbellek doğrulama gerektirir"),
    ],
    odev="""Versioned static asset endpoint'i yaz; ETag değişimini content güncellemesiyle test et.""",
    next_link="05-01-c-bind-json-xml-cbor-msgpack-form-query-header-cookie-uri.md",
    next_title="Ders 2.5.1 — c.Bind()",
))

LESSONS.append(dict(
    file="05-01-c-bind-json-xml-cbor-msgpack-form-query-header-cookie-uri.md",
    num="2.5.1",
    title="c.Bind() — JSON, XML, CBOR, MsgPack, form, query, header, cookie, URI",
    level="🟡",
    sure="40 dk",
    prereq="2.4.27",
    nedir="""Fiber v3 `c.Bind()` ile istek gövdesini ve metadata'yı struct'a map eder. Content-Type'a göre JSON, XML, CBOR, MsgPack; ayrıca form, query, header (`reqHeader`), cookie ve URI kaynakları desteklenir.""",
    neden="""Manuel parse kod tekrarı ve tip hatası üretir.
Tek struct ile çok kaynaklı istek modeli REST handler'larını sadeleştirir.""",
    nasil="""```go
type CreateOrder struct {
    ProductID int    `json:"product_id" form:"product_id"`
    Qty       int    `json:"qty" form:"qty"`
    Source    string `reqHeader:"X-Source"`
    Session   string `cookie:"session"`
}

app.Post("/orders", func(c fiber.Ctx) error {
    var in CreateOrder
    if err := c.Bind().Body(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.JSON(fiber.Map{"ok": true, "order": in})
})
```""",
    dene="""JSON POST ve form POST ile aynı struct'ı doldur; header/cookie alanlarını da gönder.""",
    hatalar=[
        ("Content-Type uyumsuz body bind", "Doğru Bind alt metodunu seç (`Body`, `Form`)"),
        ("Header için `header` tag kullanmak", "v3'te `reqHeader` tag kullan"),
    ],
    quiz=[
        ("JSON body bind?", "`c.Bind().Body(&struct)`"),
        ("Header alanı struct tag?", "`reqHeader:\"X-Name\"`"),
    ],
    odev="""JSON + reqHeader + cookie içeren CreateUser endpoint'i yaz; curl örnekleri ekle.""",
    next_link="05-02-struct-tag-leri-json-form-query-params-reqheader-cookie.md",
    next_title="Ders 2.5.2 — Struct tag'leri",
))

LESSONS.append(dict(
    file="05-02-struct-tag-leri-json-form-query-params-reqheader-cookie.md",
    num="2.5.2",
    title="Struct tag'leri: json, form, query, params, reqHeader, cookie",
    level="🟡",
    sure="35 dk",
    prereq="2.5.1",
    nedir="""Binding tag'leri kaynak eşlemesini belirler:

| Tag | Kaynak |
|---|---|
| `json` | JSON body |
| `form` | Form / multipart |
| `query` | Query string |
| `params` | Route param |
| `reqHeader` | İstek header |
| `cookie` | Cookie |
""",
    neden="""Tek DTO farklı HTTP katmanlarından veri toplayabilir.
Tag isimlendirme Fiber v3 bind dokümantasyonuyla uyumlu olmalıdır.""",
    nasil="""```go
type SearchReq struct {
    Q      string `query:"q"`
    Page   int    `query:"page"`
    ID     string `params:"id"`
    APIKey string `reqHeader:"X-Api-Key"`
    Theme  string `cookie:"theme"`
}

app.Get("/items/:id/search", func(c fiber.Ctx) error {
    var req SearchReq
    if err := c.Bind().All(&req); err != nil {
        return err
    }
    return c.JSON(req)
})
```""",
    dene="""Query, param, header ve cookie'yi aynı istekte gönder; struct'ın dolduğunu doğrula.""",
    hatalar=[
        ("`header:\"Auth\"` tag (v2 alışkanlığı)", "v3: `reqHeader:\"Authorization\"`"),
        ("Tag adı ile gerçek param adını karıştırmak", "Route `:userId` → `params:\"userId\"`"),
    ],
    quiz=[
        ("Route param tag?", "`params:\"id\"`"),
        ("v3 header tag adı?", "`reqHeader`"),
    ],
    odev="""Tüm tag türlerini kullanan tek struct ve integration test yaz.""",
    next_link="05-03-embedded-struct-binding.md",
    next_title="Ders 2.5.3 — Embedded struct binding",
))

LESSONS.append(dict(
    file="05-03-embedded-struct-binding.md",
    num="2.5.3",
    title="Embedded struct binding",
    level="🟡",
    sure="35 dk",
    prereq="2.5.2",
    nedir="""Gömülü (embedded) struct alanları binding'de düzleştirilir; pagination, audit gibi ortak parçalar tekrar kullanılır.""",
    neden="""DRY prensibi DTO tasarımında da geçerlidir.
Embed ile tag'ler alt struct'ta kalır, üst struct temiz kalır.""",
    nasil="""```go
type Pagination struct {
    Page  int `query:"page"`
    Limit int `query:"limit"`
}

type ListUsersReq struct {
    Pagination
    Role string `query:"role"`
}

app.Get("/users", func(c fiber.Ctx) error {
    var req ListUsersReq
    if err := c.Bind().Query(&req); err != nil {
        return err
    }
    return c.JSON(req)
})
```""",
    dene="""`/users?page=2&limit=10&role=admin` — embed alanların dolduğunu doğrula.""",
    hatalar=[
        ("Embed struct'ta tag unutmak", "Her bindable alana doğru tag ekle"),
        ("Aynı tag adını embed ve parent'ta çakıştırmak", "Tag çakışmasından kaçın"),
    ],
    quiz=[
        ("Embed binding avantajı?", "Ortak alanları yeniden kullanma"),
        ("Pagination embed hangi tag?", "`query` tag'leri alt struct'ta"),
    ],
    odev="""Audit (reqHeader trace) + Pagination embed'li list endpoint tasarla.""",
    next_link="05-04-multipart-form-ve-dosya-binding.md",
    next_title="Ders 2.5.4 — Multipart ve dosya binding",
))

LESSONS.append(dict(
    file="05-04-multipart-form-ve-dosya-binding.md",
    num="2.5.4",
    title="Multipart form ve dosya binding",
    level="🟡",
    sure="40 dk",
    prereq="2.5.3",
    nedir="""`multipart/form-data` ile metin alanları ve dosyalar struct'a bind edilir. Dosya alanları `*multipart.FileHeader` veya Fiber file API ile okunur.""",
    neden="""Upload endpoint'leri en sık multipart kullanır.
Boyut limiti ve dosya tipi doğrulaması binding sonrası yapılmalıdır.""",
    nasil="""```go
type UploadForm struct {
    Title string                `form:"title"`
    File  *multipart.FileHeader `form:"file"`
}

app.Post("/upload", func(c fiber.Ctx) error {
    var in UploadForm
    if err := c.Bind().Form(&in); err != nil {
        return err
    }
    if in.File == nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    return c.JSON(fiber.Map{"title": in.Title, "filename": in.File.Filename})
})
```""",
    dene="""```bash
curl -F "title=Rapor" -F "file=@./test.pdf" http://localhost:3000/upload
```""",
    hatalar=[
        ("Dosya boyut limiti koymamak", "App Config BodyLimit ve form limit ayarla"),
        ("Filename'e güvenmek", "UUID ile yeniden adlandır, path traversal önle"),
    ],
    quiz=[
        ("Multipart bind metodu?", "`c.Bind().Form(&struct)`"),
        ("Dosya alan tipi?", "`*multipart.FileHeader`"),
    ],
    odev="""PDF/JPEG whitelist + max 5MB upload endpoint'i yaz.""",
    next_link="05-05-bind-all-tum-kaynaklardan-tek-seferde.md",
    next_title="Ders 2.5.5 — Bind.All()",
))

LESSONS.append(dict(
    file="05-05-bind-all-tum-kaynaklardan-tek-seferde.md",
    num="2.5.5",
    title="Bind.All() — tüm kaynaklardan tek seferde",
    level="🟡",
    sure="35 dk",
    prereq="2.5.4",
    nedir="""`c.Bind().All(&struct)` query, params, reqHeader, cookie ve uygun body'yi tek seferde struct'a map eder.""",
    neden="""Karmaşık endpoint'lerde ayrı ayrı Bind çağrısı unutkanlık hatası yaratır.
All() tek DTO ile tutarlı model sunar.""",
    nasil="""```go
type UpdateProfile struct {
    ID     int    `params:"id"`
    Name   string `json:"name"`
    Locale string `query:"locale"`
    Token  string `reqHeader:"Authorization"`
}

app.Put("/users/:id", func(c fiber.Ctx) error {
    var in UpdateProfile
    if err := c.Bind().All(&in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.JSON(in)
})
```""",
    dene="""Param + JSON body + query + Authorization header ile PUT isteği gönder.""",
    hatalar=[
        ("Çakışan alan adlarında öncelik bilmemek", "Tag'leri benzersiz kaynaklara dağıt"),
        ("All() ile büyük body + çok query'de performansı yok saymak", "Gerekirse ayrı Bind metodları kullan"),
    ],
    quiz=[
        ("Bind.All ne yapar?", "Tüm desteklenen kaynakları tek struct'a bağlar"),
        ("Ne zaman ayrı Bind?", "Yalnızca query veya yalnızca body gerektiğinde"),
    ],
    odev="""RESTful update endpoint'inde All() kullan; eksik alan hatalarını test et.""",
    next_link="05-06-bind-query-bind-body-bind-uri-ayri-metodlar.md",
    next_title="Ders 2.5.6 — Bind alt metodları",
))

LESSONS.append(dict(
    file="05-06-bind-query-bind-body-bind-uri-ayri-metodlar.md",
    num="2.5.6",
    title="Bind.Query / Bind.Body / Bind.URI ayrı metodlar",
    level="🟡",
    sure="30 dk",
    prereq="2.5.5",
    nedir="""Granüler binding: `Bind().Query()`, `Bind().Body()`, `Bind().URI()`, `Bind().Header()`, `Bind().Cookie()` yalnızca seçilen kaynağı parse eder.""",
    neden="""Performans ve net hata mesajı için gereksiz parse'tan kaçınırsın.
Farklı DTO'lar farklı katmanlara ayrılabilir.""",
    nasil="""```go
type QueryDTO struct {
    Page int `query:"page"`
}

type BodyDTO struct {
    Name string `json:"name"`
}

app.Post("/items", func(c fiber.Ctx) error {
    var q QueryDTO
    var b BodyDTO
    if err := c.Bind().Query(&q); err != nil {
        return err
    }
    if err := c.Bind().Body(&b); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"query": q, "body": b})
})
```""",
    dene="""Yalnızca query hatalı gönderildiğinde Body bind'in etkilenmediğini doğrula.""",
    hatalar=[
        ("Body bind'i GET endpoint'ine koymak", "HTTP semantiğine uygun kaynak seç"),
        ("Header bind'de reqHeader tag unutmak", "Struct tag `reqHeader` olmalı"),
    ],
    quiz=[
        ("Sadece query bind?", "`c.Bind().Query(&dto)`"),
        ("URI bind ne içerir?", "Route parametreleri"),
    ],
    odev="""Query + Body ayrı DTO'larla create-list endpoint çifti yaz.""",
    next_link="05-07-custom-binder-registercustombinder.md",
    next_title="Ders 2.5.7 — Custom binder",
))

LESSONS.append(dict(
    file="05-07-custom-binder-registercustombinder.md",
    num="2.5.7",
    title="Custom binder: RegisterCustomBinder",
    level="🟡",
    sure="45 dk",
    prereq="2.5.6",
    nedir="""`fiber.RegisterCustomBinder` ile özel format (Protobuf, TOML, domain-specific) veya ek doğrulama katmanı eklersin.""",
    neden="""Standart JSON/XML dışı formatlar veya kurumsal envelope yapıları custom binder gerektirir.""",
    nasil="""```go
type TOMLBody struct {
    Name string `toml:"name"`
}

func init() {
    fiber.RegisterCustomBinder("application/toml", func(c fiber.Ctx, out any) error {
        return toml.Unmarshal(c.Body(), out)
    })
}

app.Post("/toml", func(c fiber.Ctx) error {
    var in TOMLBody
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    return c.JSON(in)
})
```""",
    dene="""Custom content-type ile istek gönder; binder'ın devreye girdiğini doğrula.""",
    hatalar=[
        ("Binder'da panic fırlatmak", "error döndür, Fiber ErrorHandler'a bırak"),
        ("Content-Type eşlemesini belirsiz bırakmak", "MIME string'ini dokümante et"),
    ],
    quiz=[
        ("Custom binder kaydı?", "`RegisterCustomBinder(mime, fn)`"),
        ("Ne zaman gerekir?", "Standart format dışı body parse"),
    ],
    odev="""`application/x-msgpack` veya kurumsal JSON envelope için custom binder yaz.""",
    next_link="05-08-xmldecoder-config-3-parti-xml-kutuphanesi.md",
    next_title="Ders 2.5.8 — XMLDecoder config",
))

LESSONS.append(dict(
    file="05-08-xmldecoder-config-3-parti-xml-kutuphanesi.md",
    num="2.5.8",
    title="XMLDecoder config — 3. parti XML kütüphanesi",
    level="🟡",
    sure="35 dk",
    prereq="2.5.7",
    nedir="""`fiber.Config.XMLDecoder` ile varsayılan XML parse yerine 3. parti decoder (ör. daha toleranslı veya hızlı kütüphane) tanımlanır.""",
    neden="""Legacy XML servislerinde stdlib davranışı yetersiz kalabilir.
Merkezi decoder config tüm bind noktalarını etkiler.""",
    nasil="""```go
import "encoding/xml"

app := fiber.New(fiber.Config{
    XMLDecoder: xml.Unmarshal, // veya custom decoder func
})

type Note struct {
    Title string `xml:"title"`
}

app.Post("/xml", func(c fiber.Ctx) error {
    var n Note
    if err := c.Bind().Body(&n); err != nil {
        return err
    }
    return c.JSON(n)
})
```""",
    dene="""Geçerli ve bozuk XML gönder; decoder hata mesajlarını karşılaştır.""",
    hatalar=[
        ("XML tag namespace unutmak", "Struct xml tag'lerini şema ile eşle"),
        ("Decoder'ı nil bırakıp custom XML beklemek", "Config'de XMLDecoder set et"),
    ],
    quiz=[
        ("XMLDecoder nerede?", "`fiber.Config.XMLDecoder`"),
        ("Bind hangi decoder'ı kullanır?", "App config'teki XMLDecoder"),
    ],
    odev="""Legacy XML örneğini bind et; namespace ve attribute mapping'i dokümante et.""",
    next_link="05-09-validation-go-playground-validator-entegrasyonu.md",
    next_title="Ders 2.5.9 — Validation",
))

LESSONS.append(dict(
    file="05-09-validation-go-playground-validator-entegrasyonu.md",
    num="2.5.9",
    title="Validation: go-playground/validator entegrasyonu",
    level="🟡",
    sure="40 dk",
    prereq="2.5.8",
    nedir="""Bind sonrası `go-playground/validator` ile struct tag validation (`validate:\"required,email\"`) uygulanır. Fiber v3 validator'ı Config veya middleware ile bağlar.""",
    neden="""Syntax doğru olsa bile iş kuralları (email format, min length) validation gerektirir.
Merkezi validation tutarlı 400 yanıtları üretir.""",
    nasil="""```go
import "github.com/go-playground/validator/v10"

type RegisterReq struct {
    Email    string `json:"email" validate:"required,email"`
    Password string `json:"password" validate:"required,min=8"`
}

var validate = validator.New()

app.Post("/register", func(c fiber.Ctx) error {
    var in RegisterReq
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    if err := validate.Struct(in); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, err.Error())
    }
    return c.SendStatus(201)
})
```""",
    dene="""Geçersiz email ve kısa password ile 400; geçerli veri ile 201.""",
    hatalar=[
        ("Validation'ı bind ile karıştırmak", "Önce bind, sonra validate sırası"),
        ("Hata mesajını ham validator string olarak dönmek", "Kullanıcı dostu map'e çevir"),
    ],
    quiz=[
        ("Email validation tag?", "`validate:\"required,email\"`"),
        ("Bind vs validate sırası?", "Önce bind, sonra validate"),
    ],
    odev="""Validation hatalarını alan bazlı JSON map'e dönüştüren helper yaz.""",
    next_link="05-10-sync-pool-ile-binding-performansi.md",
    next_title="Ders 2.5.10 — sync.Pool binding",
))

LESSONS.append(dict(
    file="05-10-sync-pool-ile-binding-performansi.md",
    num="2.5.10",
    title="sync.Pool ile binding performansı",
    level="🟡",
    sure="40 dk",
    prereq="2.5.9",
    nedir="""Yüksek QPS endpoint'lerde struct allocation'ı `sync.Pool` ile azaltırsın; bind sonrası struct'ı resetleyip pool'a geri verirsin.""",
    neden="""GC baskısı latency tail'lerini şişirir.
Pool pattern Fiber'ın kendi pool felsefesiyle uyumludur — dikkatli kullanımda kazanç sağlar.""",
    nasil="""```go
var reqPool = sync.Pool{New: func() any {
    return new(CreateOrder)
}}

app.Post("/orders/fast", func(c fiber.Ctx) error {
    in := reqPool.Get().(*CreateOrder)
    defer func() {
        *in = CreateOrder{} // reset
        reqPool.Put(in)
    }()
    if err := c.Bind().Body(in); err != nil {
        return err
    }
    return c.JSON(fiber.Map{"product_id": in.ProductID})
})
```""",
    dene="""Pool'lu ve poolsuz endpoint benchmark (`go test -bench` veya wrk) karşılaştır.""",
    hatalar=[
        ("Reset etmeden pool'a geri koymak", "Struct'ı zero value'ya sıfırla"),
        ("Pool'dan alınan pointer'ı goroutine'e taşımak", "Request scope içinde kullan"),
    ],
    quiz=[
        ("sync.Pool ne sağlar?", "Geçici obje yeniden kullanımı, daha az allocation"),
        ("Put öncesi ne yapılmalı?", "Struct reset / temizleme"),
    ],
    odev="""Bind + pool + validation pipeline benchmark raporu hazırla.""",
    next_link="06-01-app-state-uygulama-geneli-durum.md",
    next_title="Ders 2.6.1 — app.State()",
))

LESSONS.append(dict(
    file="06-01-app-state-uygulama-geneli-durum.md",
    num="2.6.1",
    title="app.State() — uygulama geneli durum",
    level="🟡",
    sure="35 dk",
    prereq="2.5.10",
    nedir="""`app.State()` tek process içinde uygulama geneli key-value durum sağlar; istekler arası paylaşılan cache, sayaç veya feature flag tutmak için kullanılır.""",
    neden="""Global değişken yerine Fiber yönetimli state daha kontrollü lifecycle sunar.
Prefork/coklu process'te yeterli değildir — SharedState gerekir.""",
    nasil="""```go
app := fiber.New()

app.Hooks().OnListen(func(_ fiber.ListenData) error {
    app.State().Set("started_at", time.Now().Unix())
    return nil
})

app.Get("/uptime-meta", func(c fiber.Ctx) error {
    started, _ := app.State().Get("started_at")
    return c.JSON(fiber.Map{"started_at": started})
})
```""",
    dene="""State'e değer yaz, farklı isteklerde okunabildiğini doğrula.""",
    hatalar=[
        ("State'i prefork ortamında source of truth sanmak", "Çoklu process için SharedState kullan"),
        ("Büyük objeleri state'te tutmak", "Memory leak — TTL veya external store"),
    ],
    quiz=[
        ("app.State() kapsamı?", "Tek Fiber app process'i"),
        ("Prefork'ta alternatif?", "SharedState + SharedStorage"),
    ],
    odev="""In-memory feature flag'i State ile yönet; admin endpoint ile toggle et.""",
    next_link="06-02-sharedstate-prefork-safe-coklu-process-durum.md",
    next_title="Ders 2.6.2 — SharedState",
))

LESSONS.append(dict(
    file="06-02-sharedstate-prefork-safe-coklu-process-durum.md",
    num="2.6.2",
    title="SharedState — prefork-safe, çoklu process durum",
    level="🟡",
    sure="40 dk",
    prereq="2.6.1",
    nedir="""`SharedState`, `SharedStorage` backend üzerinden prefork-safe paylaşımlı durum sağlar. Worker process'ler aynı key space'i görür.""",
    neden="""Prefork açıkken her child ayrı bellek alanına sahiptir; normal State senkronize olmaz.
Rate limit counter, distributed lock benzeri ihtiyaçlar SharedState ister.""",
    nasil="""```go
app := fiber.New(fiber.Config{
    Prefork:       true,
    SharedStorage: memory.New(), // ornek — prod'da redis vb.
})

app.Get("/counter", func(c fiber.Ctx) error {
    ss := app.SharedState()
    n, _ := ss.Get("hits")
    hits, _ := n.(int)
    hits++
    _ = ss.Set("hits", hits)
    return c.JSON(fiber.Map{"hits": hits})
})
```""",
    dene="""Prefork açık/kapalı hit counter davranışını karşılaştır.""",
    hatalar=[
        ("SharedStorage seçmeden SharedState kullanmak", "Config.SharedStorage zorunlu"),
        ("Race condition — read-modify-write", "Storage atomic operasyon veya lock"),
    ],
    quiz=[
        ("SharedState ne çözer?", "Çoklu process arası paylaşımlı durum"),
        ("Hangi config gerekir?", "SharedStorage (+ opsiyonel SharedStatePrefix)"),
    ],
    odev="""Redis SharedStorage ile cross-worker counter kur.""",
    next_link="06-03-setjson-getjson-setmsgpack-setcbor-setxml.md",
    next_title="Ders 2.6.3 — Codec helpers",
))

LESSONS.append(dict(
    file="06-03-setjson-getjson-setmsgpack-setcbor-setxml.md",
    num="2.6.3",
    title="SetJSON, GetJSON, SetMsgPack, SetCBOR, SetXML",
    level="🟡",
    sure="35 dk",
    prereq="2.6.2",
    nedir="""SharedState codec-aware helper'lar: `SetJSON`/`GetJSON`, `SetMsgPack`, `SetCBOR`, `SetXML` struct'ları serialize ederek saklar.""",
    neden="""Ham `Set(any)` yerine typed codec tutarlı encoding ve versiyonlama sağlar.
Büyük struct'ları verimli binary formatla saklayabilirsin.""",
    nasil="""```go
type Config struct {
    Theme string `json:"theme"`
    Lang  string `json:"lang"`
}

app.Get("/config", func(c fiber.Ctx) error {
    ss := app.SharedState()
    var cfg Config
    if err := ss.GetJSON("site_config", &cfg); err != nil {
        cfg = Config{Theme: "light", Lang: "tr"}
        _ = ss.SetJSON("site_config", cfg)
    }
    return c.JSON(cfg)
})
```""",
    dene="""GetJSON miss → default set; ikinci istekte cache hit doğrula.""",
    hatalar=[
        ("GetJSON tip uyuşmazlığı", "Struct tipini sabit tut, migration planla"),
        ("Boş key kullanmak", "SharedState boş key'de no-op"),
    ],
    quiz=[
        ("JSON saklama?", "`SetJSON` / `GetJSON`"),
        ("Binary alternatif?", "MsgPack veya CBOR helper'ları"),
    ],
    odev="""Site config'i SharedState JSON'da tut; PUT ile güncelle.""",
    next_link="06-04-sharedstorage-ve-sharedstateprefix.md",
    next_title="Ders 2.6.4 — SharedStorage",
))

LESSONS.append(dict(
    file="06-04-sharedstorage-ve-sharedstateprefix.md",
    num="2.6.4",
    title="SharedStorage ve SharedStatePrefix",
    level="🟡",
    sure="35 dk",
    prereq="2.6.3",
    nedir="""`SharedStorage` arka uç driver'ı (memory, redis, …) tanımlar. `SharedStatePrefix` aynı storage'ı paylaşan uygulamalarda key çakışmasını önler.""",
    neden="""Multi-tenant veya staging/prod aynı Redis'te prefix olmadan veri karışır.""",
    nasil="""```go
app := fiber.New(fiber.Config{
    SharedStorage:      redis.New(...),
    SharedStatePrefix:  "myapp:prod:",
})
```""",
    dene="""İki farklı prefix ile aynı key adının izole kaldığını test et.""",
    hatalar=[
        ("Prefix sonuna ayırıcı koymamak", "Tutarlı `app:v1:` formatı kullan"),
        ("SharedStorage olmadan prefork + shared ihtiyaç", "Driver seç ve test et"),
    ],
    quiz=[
        ("SharedStatePrefix amacı?", "Key namespace izolasyonu"),
        ("SharedStorage ne?", "Paylaşımlı state backend arayüzü"),
    ],
    odev="""Staging ve prod prefix stratejisini README'de belgele.""",
    next_link="06-05-services-bagimlilik-ve-yasam-dongusu-yonetimi.md",
    next_title="Ders 2.6.5 — Services",
))

LESSONS.append(dict(
    file="06-05-services-bagimlilik-ve-yasam-dongusu-yonetimi.md",
    num="2.6.5",
    title="Services — bağımlılık ve yaşam döngüsü yönetimi",
    level="🟡",
    sure="45 dk",
    prereq="2.6.4",
    nedir="""Fiber v3 `Services` API'si DI benzeri servis kaydı, çözümleme ve yaşam döngüsü (init/start/stop) yönetir.""",
    neden="""Handler içinde `db := open()` anti-pattern'i test edilebilirliği öldürür.
Services ile bağımlılıklar merkezi ve mock'lanabilir olur.""",
    nasil="""```go
type UserRepo interface {
    Find(id int) (string, error)
}

type userRepo struct{}

func (r userRepo) Find(id int) (string, error) {
    return "Ali", nil
}

func main() {
    app := fiber.New()
    app.Services().Register(UserRepo(userRepo{}))

    app.Get("/users/:id", func(c fiber.Ctx) error {
        repo := app.Services().Get(UserRepo(nil)).(UserRepo)
        name, _ := repo.Find(1)
        return c.JSON(fiber.Map{"name": name})
    })
    app.Listen(":3000")
}
```""",
    dene="""Mock repo register edip handler'ın mock'u kullandığını unit test ile doğrula.""",
    hatalar=[
        ("Service'i her istekte yeniden register", "Startup'ta bir kez kaydet"),
        ("Interface yerine concrete type inject", "Test için interface tercih et"),
    ],
    quiz=[
        ("Services ne sağlar?", "DI ve lifecycle yönetimi"),
        ("Handler'da repo nasıl alınır?", "`app.Services().Get(...)`"),
    ],
    odev="""DB + Cache servislerini Register et; handler'lar interface üzerinden kullansın.""",
    next_link="06-06-service-bagimliliklari-dependson.md",
    next_title="Ders 2.6.6 — DependsOn",
))

LESSONS.append(dict(
    file="06-06-service-bagimliliklari-dependson.md",
    num="2.6.6",
    title="Service bağımlılıkları (DependsOn)",
    level="🟡",
    sure="40 dk",
    prereq="2.6.5",
    nedir="""`DependsOn` servis başlatma sırasını tanımlar: örneğin `OrderService` → `PaymentService` → `DB` zinciri.""",
    neden="""Yanlış init sırası nil pointer veya half-ready servis hatası üretir.
Açık bağımlılık grafiği startup hatalarını erken yakalar.""",
    nasil="""```go
// Ornek: PaymentService DB'ye bagimli
app.Services().
    Register(dbService{}).
    Register(paymentService{}, fiber.ServiceConfig{
        DependsOn: []any{(*dbService)(nil)},
    })
```""",
    dene="""DB servisi kasıtlı fail edildiğinde dependent servisin start etmediğini logla.""",
    hatalar=[
        ("Döngüsel DependsOn", "Dependency graph'ta cycle oluşturma"),
        ("DependsOn tipini yanlış vermek", "Interface veya concrete pointer tipi tutarlı olsun"),
    ],
    quiz=[
        ("DependsOn ne belirler?", "Servis başlatma sırası"),
        ("Cycle riski?", "A→B→A bağımlılığı startup'ı kırar"),
    ],
    odev="""DB → Cache → API servis grafiği çiz; DependsOn ile uygula.""",
    next_link="06-07-oninit-onstart-onstop-hook-lari.md",
    next_title="Ders 2.6.7 — Service hook'ları",
))

LESSONS.append(dict(
    file="06-07-oninit-onstart-onstop-hook-lari.md",
    num="2.6.7",
    title="OnInit, OnStart, OnStop hook'ları",
    level="🟡",
    sure="40 dk",
    prereq="2.6.6",
    nedir="""Servis lifecycle hook'ları: `OnInit` kayıt, `OnStart` ayağa kalkış, `OnStop` graceful shutdown sırasında temizlik.""",
    neden="""DB pool, message consumer gibi kaynaklar shutdown'da kapatılmazsa leak olur.
Hook sırası öngörülebilir kapanış sağlar.""",
    nasil="""```go
type Worker struct{ stop chan struct{} }

func (w *Worker) OnStart(_ context.Context) error {
    go w.loop()
    return nil
}

func (w *Worker) OnStop(_ context.Context) error {
    close(w.stop)
    return nil
}

func (w *Worker) loop() {
    for {
        select {
        case <-w.stop:
            return
        case <-time.After(time.Second):
            // is
        }
    }
}
```""",
    dene="""SIGINT ile kapanışta OnStop log'landığını ve goroutine'in durduğunu doğrula.""",
    hatalar=[
        ("OnStop'ta blocking işlem", "Timeout'lu context kullan"),
        ("OnStart'ta hata dönüp app'i yarım bırakmak", "Startup fail-fast stratejisi belirle"),
    ],
    quiz=[
        ("OnStop ne zaman?", "Graceful shutdown"),
        ("OnInit vs OnStart?", "Init hazırlık, Start aktif çalışma"),
    ],
    odev="""Background worker servisi yaz; OnStart/OnStop ile temiz lifecycle göster.""",
    next_link="07-01-fiber-acquireclient-releaseclient.md",
    next_title="Ders 2.7.1 — HTTP Client pool",
))

LESSONS.append(dict(
    file="07-01-fiber-acquireclient-releaseclient.md",
    num="2.7.1",
    title="fiber.AcquireClient() / ReleaseClient() — v3 client paketi",
    level="🟡",
    sure="40 dk",
    prereq="2.6.7",
    nedir="""Fiber v3 HTTP client **`github.com/gofiber/fiber/v3/client`** paketindedir. v2'deki `fiber.AcquireClient()` / `ReleaseClient()` yerine `client.New()` ile kalıcı client ve `client.AcquireRequest()` / `client.ReleaseRequest()` ile istek pool'u kullanılır.

| v2 | v3 |
|---|---|
| `fiber.AcquireClient()` | `client.New()` |
| `fiber.ReleaseClient(c)` | client yaşam döngüsü / `Close()` |
| — | `client.AcquireRequest()` / `ReleaseRequest()` |
""",
    neden="""Pool tabanlı client allocation ve GC baskısını azaltır.
v3 client axios-benzeri config, hook ve retry addon sunar.""",
    nasil="""```go
import (
    "github.com/gofiber/fiber/v3/client"
)

func main() {
    cc := client.New().
        SetBaseURL("https://httpbin.org").
        SetTimeout(5 * time.Second)

    req := client.AcquireRequest()
    defer client.ReleaseRequest(req)

    req.SetClient(cc)
    req.SetMethod("GET")
    req.SetURL("/get")

    resp, err := req.Send()
    if err != nil {
        panic(err)
    }
    defer resp.Close()
    fmt.Println(resp.StatusCode(), resp.String())
}
```""",
    dene="""AcquireRequest/ReleaseRequest ile 100 ardışık istek at; allocation profilini poolsuz kodla kıyasla.""",
    hatalar=[
        ("v2 AcquireClient import etmek", "v3 `client` paketine geç"),
        ("ReleaseRequest sonrası req kullanmak", "Use-after-release data race riski"),
    ],
    quiz=[
        ("v3 client nasıl oluşturulur?", "`client.New()`"),
        ("Request pool geri verme?", "`client.ReleaseRequest(req)`"),
    ],
    odev="""v2 AcquireClient kullanan kodu v3 client paketine migrate et; notlarını yaz.""",
    next_link="07-02-get-post-put-delete-istekleri.md",
    next_title="Ders 2.7.2 — GET/POST/PUT/DELETE",
))

LESSONS.append(dict(
    file="07-02-get-post-put-delete-istekleri.md",
    num="2.7.2",
    title="GET/POST/PUT/DELETE istekleri",
    level="🟡",
    sure="35 dk",
    prereq="2.7.1",
    nedir="""v3 client axios-style kısayollar sunar: `Get`, `Post`, `Put`, `Delete` — base URL ve default header client'ta tanımlı kalır.""",
    neden="""Her outbound çağrıda boilerplate azaltır.
REST microservice mesh'te standart CRUD dış çağrıları bu API ile okunaklı olur.""",
    nasil="""```go
cc := client.New().SetBaseURL("https://api.example.com")

// GET
resp, err := cc.Get("/users/1")
if err != nil { return err }
defer resp.Close()

// POST JSON
resp, err = cc.Post("/users", client.Config{
    Body: map[string]any{"name": "Ayse"},
})

// PUT
resp, err = cc.Put("/users/1", client.Config{Body: fiber.Map{"name": "Ayse Y."}})

// DELETE
resp, err = cc.Delete("/users/1")
```""",
    dene="""httpbin veya mock server'a dört metodu sırayla gönder; status kodlarını logla.""",
    hatalar=[
        ("resp.Close unutmak", "defer resp.Close() ile connection leak önle"),
        ("Error HTTP status'i success sanmak", "resp.StatusCode() kontrol et"),
    ],
    quiz=[
        ("POST body nasıl?", "`client.Config{Body: struct/map}`"),
        ("Base URL nerede?", "client.New().SetBaseURL(...)"),
    ],
    odev="""User CRUD proxy handler yaz; inbound Fiber → outbound client CRUD.""",
    next_link="07-03-header-query-body-timeout-ayarlari.md",
    next_title="Ders 2.7.3 — Client config",
))

LESSONS.append(dict(
    file="07-03-header-query-body-timeout-ayarlari.md",
    num="2.7.3",
    title="Header, query, body, timeout ayarları",
    level="🟡",
    sure="35 dk",
    prereq="2.7.2",
    nedir="""Client seviyesinde default header/timeout; istek seviyesinde `client.Config` ile override: `AddHeader`, `Param`, `PathParam`, `SetTimeout`.""",
    neden="""Auth token tüm isteklere client'ta; tek seferlik timeout istek config'te.
Yanlış timeout upstream outage'ta goroutine birikimine yol açar.""",
    nasil="""```go
cc := client.New().
    SetBaseURL("https://api.example.com").
    AddHeader("Authorization", "Bearer TOKEN").
    SetTimeout(3 * time.Second)

resp, err := cc.Get("/search", client.Config{
    Param: map[string]string{"q": "fiber", "limit": "10"},
    AddHeader: map[string]string{"X-Trace": "abc"},
    SetTimeout: 1 * time.Second, // bu istek icin override
})
```""",
    dene="""Kısa timeout ile yavaş endpoint'e istek; context deadline exceeded benzeri hata yakala.""",
    hatalar=[
        ("Global timeout=0 — sınırsız bekleme", "Her client için makul default timeout"),
        ("Query için body göndermek", "GET'te Param/Query kullan"),
    ],
    quiz=[
        ("Query param config?", "`Param: map[string]string`"),
        ("Timeout override?", "client.Config.SetTimeout"),
    ],
    odev="""Retry'sız client wrapper: default 5s timeout + per-request override.""",
    next_link="07-04-streaming-response-body.md",
    next_title="Ders 2.7.4 — Streaming response",
))

LESSONS.append(dict(
    file="07-04-streaming-response-body.md",
    num="2.7.4",
    title="Streaming response body",
    level="🟡",
    sure="40 dk",
    prereq="2.7.3",
    nedir="""v3 client büyük yanıtları belleğe almadan stream edebilir; `resp.BodyStream()` veya iterator ile parça parça okuma yapılır.""",
    neden="""GB boyutlu export/indirme tek `resp.Body()` ile OOM riski taşır.
Streaming downstream'e proxy'de kritiktir.""",
    nasil="""```go
resp, err := cc.Get("/large-export")
if err != nil { return err }
defer resp.Close()

stream := resp.BodyStream()
buf := make([]byte, 32*1024)
for {
    n, err := stream.Read(buf)
    if n > 0 {
        // isle veya downstream'e yaz
        _, _ = os.Stdout.Write(buf[:n])
    }
    if err == io.EOF {
        break
    }
    if err != nil {
        return err
    }
}
```""",
    dene="""Büyük dosya endpoint'inden stream oku; bellek kullanımının sabit kaldığını gözlemle.""",
    hatalar=[
        ("Tüm body'yi ReadAll ile çekmek", "Büyük payload'ta stream kullan"),
        ("Stream'i kapatmadan bırakmak", "defer resp.Close()"),
    ],
    quiz=[
        ("Streaming neden?", "Bellek verimli büyük yanıt işleme"),
        ("EOF handling?", "io.EOF'da döngüden çık"),
    ],
    odev="""Upstream stream'i Fiber `SendStream` ile downstream'e proxy et.""",
    next_link="07-05-hostclient-ve-lbclient-yuk-dengeleme.md",
    next_title="Ders 2.7.5 — HostClient ve LBClient",
))

LESSONS.append(dict(
    file="07-05-hostclient-ve-lbclient-yuk-dengeleme.md",
    num="2.7.5",
    title="HostClient ve LBClient — yük dengeleme",
    level="🟡",
    sure="45 dk",
    prereq="2.7.4",
    nedir="""`HostClient` tek host'a optimize client; `LBClient` birden fazla upstream arasında yük dağıtır (round-robin vb.).""",
    neden="""Microservice replica'larına manuel URL rotasyonu hataya açıktır.
LBClient health ve dağıtım mantığını merkezileştirir.""",
    nasil="""```go
hc := client.NewHostClient("https://api-1.internal")

lb := client.NewLBClient([]string{
    "https://api-1.internal",
    "https://api-2.internal",
    "https://api-3.internal",
})

resp, err := lb.Get("/health")
defer resp.Close()
```""",
    dene="""Bir upstream'i kapat; LBClient'ın diğerine yönlendiğini gözlemle.""",
    hatalar=[
        ("LB without health check", "Ölü node'a sürekli istek — health stratejisi ekle"),
        ("HostClient'ı farklı host URL ile karıştırmak", "Host sabit, path değişir"),
    ],
    quiz=[
        ("LBClient ne yapar?", "Çoklu upstream arasında istek dağıtır"),
        ("HostClient ne zaman?", "Tek host yüksek performans client"),
    ],
    odev="""3 replica mock server + LBClient ile basit yük dengeleme demo'su.""",
    next_link="07-06-mevcut-fasthttp-client-tan-olusturma.md",
    next_title="Ders 2.7.6 — fasthttp client",
))

LESSONS.append(dict(
    file="07-06-mevcut-fasthttp-client-tan-olusturma.md",
    num="2.7.6",
    title="Mevcut fasthttp client'tan oluşturma",
    level="🟡",
    sure="40 dk",
    prereq="2.7.5",
    nedir="""Mevcut `*fasthttp.Client` veya HostClient'ı Fiber v3 client'a `NewWithHostClient` / benzeri adapter ile sarmalayarak hook, retry ve config tutarlılığı sağlarsın.""",
    neden="""Legacy fasthttp tuning (TLS, max conns) boşa gitmesin.
Kademeli migration'da mevcut client altyapısını korursun.""",
    nasil="""```go
import "github.com/valyala/fasthttp"

raw := &fasthttp.Client{
    MaxConnsPerHost: 512,
    ReadTimeout:     5 * time.Second,
}

cc := client.NewWithHostClient(raw, "https://legacy.internal")

resp, err := cc.Get("/status")
defer resp.Close()
```""",
    dene="""Önceden tune edilmiş fasthttp client ile Fiber client davranışını kıyasla.""",
    hatalar=[
        ("İki ayrı client pool'u paralel kullanmak", "Mümkünse tek sarmalanmış client"),
        ("fasthttp timeout ile Fiber timeout çakışması", "Tek katmanda net timeout belirle"),
    ],
    quiz=[
        ("Neden wrap?", "Mevcut fasthttp ayarlarını korumak"),
        ("NewWithHostClient ne alır?", "fasthttp client + base host"),
    ],
    odev="""Legacy fasthttp client'ı Fiber v3'e taşı; connection limit ayarlarını belgele.""",
    next_link="07-07-iterator-metodlari-go-1-23-range.md",
    next_title="Ders 2.7.7 — Iterator metodları",
))

LESSONS.append(dict(
    file="07-07-iterator-metodlari-go-1-23-range.md",
    num="2.7.7",
    title="Iterator metodları (Go 1.23+ range)",
    level="🟡",
    sure="35 dk",
    prereq="2.7.6",
    nedir="""Fiber v3 client Go 1.23+ iterator/range desteği sunar; header, cookie, redirect chain gibi koleksiyonlar `range` ile dolaşılabilir.""",
    neden="""Index-based loop yerine modern Go range sözdizimi okunabilirliği artırır.
Yanlış indeks sınırı hatası azalır.""",
    nasil="""```go
resp, err := cc.Get("/headers-echo")
if err != nil { return err }
defer resp.Close()

// Ornek: response header iterator (API dokumantasyonuna gore)
for name, value := range resp.Header.All() {
    fmt.Println(name, value)
}
```""",
    dene="""Go 1.23+ ile header iterator örneğini çalıştır; eski for-loop ile satır sayısını kıyasla.""",
    hatalar=[
        ("Go 1.22'de iterator API kullanmak", "Go sürümünü go.mod'da kontrol et"),
        ("Iterator sırasına bağlı logic", "Sıra garantisi yoksa map gibi davran"),
    ],
    quiz=[
        ("Iterator avantajı?", "Modern range, daha az boilerplate"),
        ("Minimum Go sürümü?", "1.23+ (iterator desteği)"),
    ],
    odev="""Response header ve cookie iterator'ını loglayan debug helper yaz.""",
    next_link="07-08-retry-addon-otomatik-yeniden-deneme.md",
    next_title="Ders 2.7.8 — Retry addon",
))

LESSONS.append(dict(
    file="07-08-retry-addon-otomatik-yeniden-deneme.md",
    num="2.7.8",
    title="Retry addon — otomatik yeniden deneme",
    level="🟡",
    sure="40 dk",
    prereq="2.7.7",
    nedir="""Fiber client retry addon geçici hatalarda (5xx, network blip) otomatik yeniden deneme yapar; backoff ve max attempt yapılandırılabilir.""",
    neden="""Dağıtık sistemlerde transient failure normaldir.
Retry idempotent isteklerde availability artırır; POST'ta dikkat gerekir.""",
    nasil="""```go
import "github.com/gofiber/fiber/v3/client/retry"

cc := client.New().
    SetBaseURL("https://flaky.api").
    Use(retry.New(retry.Config{
        Max:     3,
        Backoff: retry.BackoffLinear(200 * time.Millisecond),
    }))

resp, err := cc.Get("/maybe-500")
defer resp.Close()
```""",
    dene="""%50 503 dönen mock server'da retry sayısını logla.""",
    hatalar=[
        ("Non-idempotent POST'a blind retry", "Yalnızca GET/PUT idempotent veya idempotency key ile"),
        ("Sonsuz retry", "Max attempt ve toplam timeout sınırı koy"),
    ],
    quiz=[
        ("Retry ne zaman güvenli?", "Idempotent isteklerde"),
        ("Backoff neden?", "Thundering herd önleme"),
    ],
    odev="""Retry + circuit breaker kombinasyonu için tasarım notu yaz.""",
    next_link="07-09-dialdualstack-ipv6-destegi.md",
    next_title="Ders 2.7.9 — DialDualStack",
))

LESSONS.append(dict(
    file="07-09-dialdualstack-ipv6-destegi.md",
    num="2.7.9",
    title="DialDualStack — IPv6 desteği",
    level="🟡",
    sure="35 dk",
    prereq="2.7.8",
    nedir="""`DialDualStack` client'ın IPv4 ve IPv6 üzerinden bağlantı kurmasını sağlar; dual-stack ortamlarda doğru adres ailesi seçimi Happy Eyeballs benzeri davranışla iyileşir.""",
    neden="""Saf IPv4 client IPv6-only veya dual-stack hedeflerde bağlantı hatası verir.
Modern hosting IPv6 desteği gerektirir.""",
    nasil="""```go
cc := client.New(client.Config{
    DialDualStack: true,
    SetTimeout:    5 * time.Second,
})

resp, err := cc.Get("https://ipv6.google.com")
if err != nil {
    log.Println("ipv6 erisim:", err)
}
defer resp.Close()
```""",
    dene="""Dual-stack ve IPv4-only ortamda aynı host'a istek; DialDualStack açık/kapalı farkını not et.""",
    hatalar=[
        ("IPv6 DNS yokken dual stack beklemek", "Altyapı IPv6 hazır mı kontrol et"),
        ("DialDualStack'i latency fix sanmak", "Asıl kazanç connectivity; ölçümle doğrula"),
    ],
    quiz=[
        ("DialDualStack ne sağlar?", "IPv4/IPv6 birlikte dial"),
        ("Ne zaman açılır?", "Dual-stack network ve IPv6 hedefler"),
    ],
    odev="""Client config profili: prod (dual stack), dev (IPv4 only) — farkları README'ye yaz.""",
    next_link=None,
    next_title=None,
))
