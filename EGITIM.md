# Go 1.26.4 + Fiber v3 Uçtan Uca Eğitim

**Hazırlayan:** Serhan KARAKOÇ  
**GitHub:** [github.com/serhankarakoc](https://github.com/serhankarakoc)  
**LinkedIn:** [linkedin.com/in/serhankarakoc](https://www.linkedin.com/in/serhankarakoc/)

---

## Bu Eğitim Kimin İçin?

| Profil | Açıklama |
|--------|----------|
| **Tam sıfır** | Hiç Go bilmiyorsun; belki Python/PHP/JS biliyorsun veya hiç kod yazmadın |
| **Backend meraklısı** | API, veritabanı, sunucu kavramlarını öğrenmek istiyorsun |
| **Fiber v2 kullanıcısı** | v3'e geçmek ve yeni özellikleri öğrenmek istiyorsun |
| **Uzman adayı** | Üretim ortamında çalışan, testli, güvenli, ölçeklenebilir API yazmak istiyorsun |

**Eğitim hedefi:** Sıfırdan başlayıp Go 1.26.4 ve Fiber v3 ile üretim kalitesinde REST API geliştirebilen, deploy edebilen, test yazabilen bir geliştirici olmak.

**Teknoloji yığını:** Go 1.26.4 · Fiber v3 · PostgreSQL · Redis · Docker · Git

> **Ders içerikleri (474 ders — tamamlandı):** [egitim/README.md](egitim/README.md) → [Bölüm 0'dan başla](egitim/bolum-00/01-programlama-nedir.md)

---

## Nasıl Okunur? (En Basit Seviyeden Uzmanlığa)

Bu eğitim **aptal-proof** (herkesin anlayabileceği) prensibiyle yazılacaktır. Her ders şu yapıyı izler:

1. **Bu nedir?** — Kavramı günlük hayattan örnekle anlat
2. **Neden lazım?** — Gerçek hayatta nerede kullanılır?
3. **Nasıl yazılır?** — Adım adım kod, satır satır açıklama
4. **Dene** — Sen yaz, çalıştır, hatayı gör, düzelt
5. **Sık hata** — Herkesin yaptığı yanlışlar
6. **Mini quiz** — Anladın mı? (3–5 soru)
7. **Ödev** — Küçük ama gerçek bir görev

### Seviye İşaretleri

| İşaret | Seviye | Kimler için? |
|--------|--------|--------------|
| 🟢 | Başlangıç | İlk kez görüyorsun |
| 🟡 | Orta | Temelleri biliyorsun, derinleşiyoruz |
| 🔴 | İleri | Üretim, performans, mimari |
| 🏆 | Uzman | Senaryo, mimari karar, optimizasyon |

### Öğrenme Yolu (Zorunlu Sıra)

```mermaid
flowchart TD
    A[🟢 Bölüm 0<br/>Bilgisayar + HTTP temeli] --> B[🟢 Bölüm 1<br/>Go sıfırdan]
    B --> C[🟢 Bölüm 2<br/>Fiber ilk adım]
    C --> D[🟡 Bölüm 3<br/>Middleware]
    D --> E[🟡 Bölüm 4<br/>API + Veritabanı]
    E --> F[🔴 Bölüm 5<br/>İleri konular]
    F --> G[🔴 Bölüm 6<br/>Test]
    G --> H[🔴 Bölüm 7<br/>Deploy]
    H --> I[🏆 Bölüm 8<br/>Capstone Proje]
    I --> J[🏆 Bölüm 9<br/>Uzmanlık]
```

> **Kural:** Bir bölümü bitirmeden sonrakine geçme. Her bölümün sonunda "Hazır mısın?" kontrol listesi var.

---

## İçindekiler

### Temel Yol (🟢 → 🟡)
- [Bölüm 0 — Bilgisayar, İnternet ve HTTP Temelleri](#bölüm-0--bilgisayar-internet-ve-http-temelleri)
- [Bölüm 1 — Go 1.26.4: Sıfırdan Uzmanlığa](#bölüm-1--go-1264-sıfırdan-uzmanlığa)
- [Bölüm 2 — Fiber v3: İlk Adımdan İleri API'ye](#bölüm-2--fiber-v3-ilk-adımdan-ileri-apiye)
- [Bölüm 3 — Middleware ve Güvenlik (Tam Katalog)](#bölüm-3--middleware-ve-güvenlik-tam-katalog)
- [Bölüm 4 — API Geliştirme ve Veritabanı](#bölüm-4--api-geliştirme-ve-veritabanı)

### İleri Yol (🔴 → 🏆)
- [Bölüm 5 — İleri Seviye Go + Fiber](#bölüm-5--ileri-seviye-go--fiber)
- [Bölüm 6 — Test, Kalite ve CI/CD](#bölüm-6--test-kalite-ve-cicd)
- [Bölüm 7 — Üretim Ortamına Hazırlık](#bölüm-7--üretim-ortamına-hazırlık)
- [Bölüm 8 — Capstone Proje: TaskFlow API](#bölüm-8--capstone-proje-taskflow-api)
- [Bölüm 9 — Uzmanlık ve Mimari](#bölüm-9--uzmanlık-ve-mimari)

### Destek
- [Ekler (A–M)](#ekler)
- [Kapsam Kontrol Listesi](#kapsam-kontrol-listesi-tüm-özellikler)
- [Süre Tablosu](#süre-tablosu)
- [Kaynaklar](#kaynaklar)

---

## Bölüm 0 — Bilgisayar, İnternet ve HTTP Temelleri

> 🟢 **Amaç:** Kod yazmadan önce "sunucu ne demek, API ne demek" sorularını cevapla. Hiç bilmeyen biri buradan başlar.

| # | Konu | Ne öğreneceksin? |
|---|------|------------------|
| 0.1 | Programlama nedir? Derleyici vs yorumlayıcı | Go neden derlenen bir dil? |
| 0.2 | Terminal / komut satırı kullanımı (Windows PowerShell) | `cd`, `ls`, `mkdir` gibi temel komutlar |
| 0.3 | Git ve GitHub temelleri | `git init`, `commit`, `push`, branch |
| 0.4 | İnternet nasıl çalışır? (basit diyagram) | İstek → sunucu → yanıt |
| 0.5 | **HTTP protokolü** — method, header, body, status code | GET/POST/PUT/DELETE ne demek? |
| 0.6 | **JSON nedir?** — `{}`, `[]`, key-value | API'ler neden JSON konuşur? |
| 0.7 | **REST API** kavramı — endpoint, resource, CRUD | `/users`, `/users/1` mantığı |
| 0.8 | **Client vs Server** — Postman / curl ile ilk istek | Sunucu olmadan API test etmek |
| 0.9 | Neden Go? (hız, basitlik, eşzamanlılık) | Diğer dillerle kısa karşılaştırma |
| 0.10 | Neden Go 1.26.4? | [Green Tea GC](https://go.dev/doc/go1.26), `new(expr)`, `errors.AsType`, `go fix` |
| 0.11 | Neden Fiber v3? | [Express benzeri API](https://docs.gofiber.io/), fasthttp performansı |
| 0.12 | Fiber v2 → v3 farkları ve geçiş özeti | [`fiber migrate --to v3`](https://docs.gofiber.io/whats_new) |
| 0.13 | Geliştirme ortamı kurulumu | Go 1.26.4, VS Code/GoLand, `gopls`, `dlv`, `air` |
| 0.14 | İlk Go dosyası: `hello.go` çalıştır | `go run`, `go build` farkı |
| 0.15 | Proje iskeleti ve klasör yapısı | `cmd/`, `internal/`, `pkg/` mantığı |

**Bölüm 0 sonu kontrol listesi:** Terminal açabiliyor musun? HTTP status 200/404/500 biliyor musun? Postman'de GET atabiliyor musun?

---

## Bölüm 1 — Go 1.26.4: Sıfırdan Uzmanlığa

### Modül 1.1 — Go'ya İlk Adım 🟢

| # | Konu |
|---|------|
| 1.1.1 | Go ekosistemi: derleyici, `go` aracı, `GOROOT`, `GOPATH`, modül sistemi |
| 1.1.2 | `go mod init`, `go.mod`, `go.sum`, `go get`, `go tidy` |
| 1.1.3 | `go run`, `go build`, `go install`, `go clean` farkları |
| 1.1.4 | Paketler, `import`, `main` paketi, `package` isimlendirme |
| 1.1.5 | Dışa aktarılan (exported) vs iç (unexported) isimler — büyük/küçük harf kuralı |
| 1.1.6 | Yorum satırları, `gofmt`, `goimports`, isimlendirme kuralları |
| 1.1.7 | Değişkenler: `var`, `:=`, sabitler `const`, `iota` |
| 1.1.8 | Temel tipler: `bool`, `string`, `int`, `int8/16/32/64`, `uint`, `float32/64` |
| 1.1.9 | `byte` vs `rune` — karakter ve Unicode |
| 1.1.10 | Sıfır değerler (zero value) — tanımsız değişken olmaz |
| 1.1.11 | `fmt` paketi: `Print`, `Printf`, `Println`, `Sprintf` |
| 1.1.12 | Kontrol akışı: `if`, `else`, `switch`, `for`, `range`, `break`, `continue` |
| 1.1.13 | Fonksiyonlar, parametreler, çoklu dönüş, isimlendirilmiş dönüş |
| 1.1.14 | Değişken sayıda argüman: `...` (variadic) |
| 1.1.15 | Anonim fonksiyonlar ve closure |
| 1.1.16 | `defer` — fonksiyon bitince çalıştır (dosya kapatma vb.) |

### Modül 1.2 — Veri Yapıları 🟢

| # | Konu |
|---|------|
| 1.2.1 | Diziler (array) — sabit boyut |
| 1.2.2 | Slice — dinamik liste, `append`, `copy`, dilimleme |
| 1.2.3 | `map` — anahtar-değer sözlüğü |
| 1.2.4 | Struct — kendi tipini tanımla, alan etiketleri (tags) |
| 1.2.5 | Struct embedding — iç içe yapılar |
| 1.2.6 | Pointer (`*`) ve adres operatörü (`&`) — basit anlatım |
| 1.2.7 | `new()` ve `make()` farkı |
| 1.2.8 | `nil` ne demek? Hangi tipler `nil` olabilir? |

### Modül 1.3 — Metodlar ve Arayüzler 🟡

| # | Konu |
|---|------|
| 1.3.1 | Metodlar — value receiver vs pointer receiver (ne zaman hangisi?) |
| 1.3.2 | Arayüz (`interface`) — Go'nun örtük (implicit) arayüz modeli |
| 1.3.3 | Boş arayüz: `any` / `interface{}` |
| 1.3.4 | Tip assertion: `v, ok := x.(Type)` |
| 1.3.5 | Tip switch: `switch v := x.(type)` |
| 1.3.6 | `io.Reader` ve `io.Writer` — Go'nun en önemli arayüzleri |
| 1.3.7 | `Stringer` arayüzü ve `fmt.Stringer` |

### Modül 1.4 — Go 1.26 Dil Özellikleri 🟡

| # | Konu |
|---|------|
| 1.4.1 | **`new(expr)`** — ifade ile pointer oluşturma ([Go 1.26](https://go.dev/doc/go1.26)) |
| 1.4.2 | **Özyinelemeli generic tipler** — kendi kendine referans veren constraint |
| 1.4.3 | **`errors.AsType`** — tip güvenli hata ayıklama |
| 1.4.4 | Generic fonksiyonlar: `func Map[T any](...)` |
| 1.4.5 | Generic tipler ve kısıtlar (constraints): `comparable`, `constraints.Ordered` |
| 1.4.6 | `any` tipi ve modern Go sözdizimi |

### Modül 1.5 — Hata Yönetimi 🟡

| # | Konu |
|---|------|
| 1.5.1 | `error` arayüzü — hata bir değerdir, exception değil |
| 1.5.2 | Hata oluşturma: `errors.New`, `fmt.Errorf` |
| 1.5.3 | Hata sarmalama: `%w` ile wrap |
| 1.5.4 | Sentinel hatalar: `var ErrNotFound = errors.New(...)` |
| 1.5.5 | Özel hata tipleri ve struct |
| 1.5.6 | `errors.Is` — hata zincirinde arama |
| 1.5.7 | `errors.As` vs **`errors.AsType`** — hangisi, ne zaman? |
| 1.5.8 | `panic` ve `recover` — ne zaman kullanılır, ne zaman kullanılmaz? |
| 1.5.9 | Hata yönetimi en iyi uygulamalar (best practices) |

### Modül 1.6 — Eşzamanlılık (Concurrency) 🟡→🔴

| # | Konu |
|---|------|
| 1.6.1 | Goroutine — `go func()` ile paralel çalıştırma |
| 1.6.2 | Channel — iletişim kanalı, `make(chan T)` |
| 1.6.3 | Buffered vs unbuffered channel |
| 1.6.4 | Channel kapatma: `close(ch)` ve `for range` |
| 1.6.5 | `select` — birden fazla channel'ı dinle |
| 1.6.6 | `sync.WaitGroup` — goroutine'lerin bitmesini bekle |
| 1.6.7 | `sync.Mutex` ve `sync.RWMutex` — kilitleme |
| 1.6.8 | `sync.Once`, `sync.Map`, `sync.Pool` |
| 1.6.9 | `context.Context` — iptal, deadline, timeout, değer taşıma |
| 1.6.10 | Context tree: `WithCancel`, `WithTimeout`, `WithDeadline`, `WithValue` |
| 1.6.11 | Worker pool deseni — pratik örnek |
| 1.6.12 | Goroutine leak — ne demek, nasıl önlenir? |
| 1.6.13 | Go 1.26: **goroutine leak profili** (`GOEXPERIMENT=goroutineleakprofile`) |

### Modül 1.7 — Standart Kütüphane (Kapsamlı) 🟡

| # | Konu |
|---|------|
| 1.7.1 | `strings` — `Split`, `Join`, `Contains`, `Replace`, `Builder` |
| 1.7.2 | `strconv` — string ↔ sayı dönüşümü |
| 1.7.3 | `time` — `Time`, `Duration`, `Parse`, `Format`, `Sleep`, `Ticker` |
| 1.7.4 | `os` — dosya, ortam değişkeni, `Getenv`, `Exit` |
| 1.7.5 | `path/filepath` — platform bağımsız yol işlemleri |
| 1.7.6 | `io` ve `bufio` — `Copy`, `ReadAll`, `Scanner`, `Reader`, `Writer` |
| 1.7.7 | `bytes` — `Buffer`, `Peek` (Go 1.26) |
| 1.7.8 | `encoding/json` — marshal, unmarshal, struct tags, `omitempty` |
| 1.7.9 | `encoding/xml`, `encoding/csv` |
| 1.7.10 | `log` ve **`log/slog`** — yapılandırılmış loglama, handler, level |
| 1.7.11 | `log/slog` çoklu handler desteği (Go 1.26) |
| 1.7.12 | `net/http` — `Handler`, `ServeMux`, `Client`, `Request`, `Response` |
| 1.7.13 | `net/url` — query parametreleri |
| 1.7.14 | `html/template` ve `text/template` — XSS güvenli şablon |
| 1.7.15 | `regexp` — düzenli ifadeler |
| 1.7.16 | `sort` — `slices` paketi ile modern sıralama |
| 1.7.17 | `maps` ve `slices` paketleri (Go 1.21+) |
| 1.7.18 | `embed` — dosyaları binary'ye gömme |
| 1.7.19 | `flag` — komut satırı argümanları |
| 1.7.20 | `math/rand/v2` — rastgele sayı (Go 1.22+) |

### Modül 1.8 — Go 1.26 Runtime ve Performans 🔴

| # | Konu |
|---|------|
| 1.8.1 | **Green Tea GC** — varsayılan çöp toplayıcı, nasıl çalışır? |
| 1.8.2 | `GOEXPERIMENT=nogreenteagc` — geri dönüş (geçici) |
| 1.8.3 | Küçük nesne tahsisi optimizasyonları |
| 1.8.4 | cgo overhead %30 azalma |
| 1.8.5 | Stack üzerinde slice allocation |
| 1.8.6 | Heap base address randomization (güvenlik) |
| 1.8.7 | **`io.ReadAll`** — ~2x hız artışı |
| 1.8.8 | **SIMD** (`GOEXPERIMENT=simd`, `simd/archsimd`) — deneysel |
| 1.8.9 | **`runtime/secret`** — hassas veri silme (deneysel) |
| 1.8.10 | `pprof` — CPU, memory, goroutine profili |
| 1.8.11 | `pprof` web UI — varsayılan flame graph (Go 1.26) |
| 1.8.12 | `runtime/trace` — execution tracer |

### Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi 🔴

| # | Konu |
|---|------|
| 1.9.1 | `crypto/rand` — güvenli rastgelelik |
| 1.9.2 | `crypto/bcrypt` / `golang.org/x/crypto/argon2` — parola hash |
| 1.9.3 | `crypto/tls` — post-quantum key exchange (varsayılan) |
| 1.9.4 | **`crypto/hpke`** — hibrit şifreleme (RFC 9180) |
| 1.9.5 | `crypto/mlkem` — ML-KEM post-quantum |
| 1.9.6 | Crypto API'lerde `io.Reader` kaldırılması — yeni kullanım |
| 1.9.7 | `testing/cryptotest` — deterministik test |
| 1.9.8 | `crypto/fips140` — FIPS modu |

### Modül 1.10 — Test, Araçlar ve Modernizasyon 🟡

| # | Konu |
|---|------|
| 1.10.1 | `testing` paketi — `TestXxx`, `BenchmarkXxx`, `ExampleXxx` |
| 1.10.2 | Tablo güdümlü testler (table-driven tests) |
| 1.10.3 | `t.Run`, subtest, parallel test |
| 1.10.4 | `testify` — assert ve mock (opsiyonel ama yaygın) |
| 1.10.5 | `go test -cover`, `-race`, `-bench` |
| 1.10.6 | **Test artifact** desteği (Go 1.26) |
| 1.10.7 | **`go fix`** — modernizasyon aracı, 20+ analyzer |
| 1.10.8 | `//go:fix inline` direktifi |
| 1.10.9 | `go vet` — statik analiz |
| 1.10.10 | `staticcheck`, `golangci-lint` |
| 1.10.11 | `go doc` — `go tool doc` yerine (Go 1.26) |
| 1.10.12 | `go mod init` varsayılan sürüm davranışı (Go 1.26) |
| 1.10.13 | `dlv` (Delve) — debugger, breakpoint, step |
| 1.10.14 | `go work` — workspace (monorepo) |

### Modül 1.11 — İleri Go Desenleri 🔴

| # | Konu |
|---|------|
| 1.11.1 | Functional options pattern |
| 1.11.2 | Builder pattern |
| 1.11.3 | Repository pattern |
| 1.11.4 | Factory pattern |
| 1.11.5 | Interface segregation — küçük arayüzler |
| 1.11.6 | Reflection (`reflect` paketi) — ne zaman, ne zaman kullanma |
| 1.11.7 | `unsafe` paketi — uyarı ve sınırlar |
| 1.11.8 | `go:generate` ve kod üretimi |
| 1.11.9 | CGO temelleri — Go + C (giriş seviyesi) |

**Bölüm 1 sonu kontrol listesi:** Struct, slice, map yazabiliyor musun? Goroutine + channel kullanabiliyor musun? JSON marshal/unmarshal yapabiliyor musun? Hata wrap edebiliyor musun?

---

## Bölüm 2 — Fiber v3: İlk Adımdan İleri API'ye

### Modül 2.1 — Framework Mimarisi 🟢

| # | Konu |
|---|------|
| 2.1.1 | Fiber nedir? [fasthttp](https://github.com/valyala/fasthttp) vs [net/http](https://pkg.go.dev/net/http) |
| 2.1.2 | Express.js benzeri API — route, middleware, handler zinciri |
| 2.1.3 | Fiber v3 mimarisi: `App`, `Router`, **`Ctx` arayüzü** |
| 2.1.4 | İlk uygulama: `Hello World` |
| 2.1.5 | `fiber.New()` ve `fiber.Config` — tüm önemli ayarlar |
| 2.1.6 | `Immutable` config — body/params kopyalama |
| 2.1.7 | `Listen` ve **`ListenConfig`** — birleşik dinleme API'si |
| 2.1.8 | `Listener` — özel listener |
| 2.1.9 | v2 → v3 kırılma değişiklikleri |
| 2.1.10 | **`fiber migrate --to v3`** CLI geçiş aracı |
| 2.1.11 | Fiber CLI (`github.com/gofiber/cli`) |

### Modül 2.2 — Hooks (Yaşam Döngüsü) 🟡

| # | Konu |
|---|------|
| 2.2.1 | `app.Hooks()` — ne işe yarar? |
| 2.2.2 | `OnPreStartupMessage` / `OnPostStartupMessage` — banner özelleştirme |
| 2.2.3 | `OnPreShutdown` / `OnPostShutdown` — kapanış sırası |
| 2.2.4 | `OnListen` — sunucu başladığında |
| 2.2.5 | Hook + `go app.Listen()` — doğru kullanım (blocking tuzağı) |
| 2.2.6 | Startup message özelleştirme (`ListenData`, `AddInfo`) |

### Modül 2.3 — Routing (Yönlendirme) 🟢→🟡

| # | Konu |
|---|------|
| 2.3.1 | HTTP metodları: `Get`, `Post`, `Put`, `Patch`, `Delete`, `Head`, `Options`, `Trace` |
| 2.3.2 | `All` — tüm metodlara yanıt |
| 2.3.3 | Route grupları (`Group`) ve prefix |
| 2.3.4 | Route parametreleri: `:id`, wildcard `*`, plus `+` |
| 2.3.5 | **Route constraints** — `:id<int>`, `:slug<alpha>`, `:uuid<uuid>` |
| 2.3.6 | **Custom constraints** — `RegisterCustomConstraint` |
| 2.3.7 | **Constraint sistemi** — `CheckConstraint`, hata mesajları |
| 2.3.8 | **`RouteChain`** — Express tarzı handler zinciri |
| 2.3.9 | **`Route`** — prefix encapsulation |
| 2.3.10 | **Named routes** — `GetRoute`, `route.URL(params)` |
| 2.3.11 | **Domain routing** — `app.Domain("api.example.com")` |
| 2.3.12 | Otomatik HEAD route (GET için) — `DisableAutoRegister` |
| 2.3.13 | Route kaldırma: `RemoveRoute` |
| 2.3.14 | `RebuildTree` — route ağacını yeniden oluştur |
| 2.3.15 | 404 ve 405 handler — özel hata sayfaları |
| 2.3.16 | Desteklenmeyen HTTP metodu → 501 |
| 2.3.17 | Handler uyumluluğu tablosu (17 handler tipi) |
| 2.3.18 | `net/http` ve `fasthttp` handler desteği |
| 2.3.19 | Express/Koa tarzı `req`/`res` ve `next` callback handler'ları |

### Modül 2.4 — Context (`fiber.Ctx`) 🟢→🟡

| # | Konu |
|---|------|
| 2.4.1 | `Ctx` arayüzü ve `DefaultCtx` |
| 2.4.2 | **`context.Context` entegrasyonu** — `c.Context()` |
| 2.4.3 | Request okuma: `Params`, `AllParams`, `Query`, `Queries` |
| 2.4.4 | `Headers`, `GetReqHeaders`, `Req`/`Res` API |
| 2.4.5 | `Body`, `BodyRaw` — immutability kuralları |
| 2.4.6 | `Cookies`, `Cookie`, `ClearCookie`, `ExpireCookie` |
| 2.4.7 | Cookie: **CHIPS**, **Partitioned**, `SameSite`, `Secure` |
| 2.4.8 | **Generic helpers**: `fiber.Params[T]`, `fiber.Query[T]`, `fiber.Get[T]`, `fiber.Convert` |
| 2.4.9 | `fiber.Locals[T]` — tip güvenli locals |
| 2.4.10 | Response: `SendString`, `SendBytes`, `JSON`, `XML`, `CBOR`, `MsgPack` |
| 2.4.11 | `Status`, `Format`, `Type`, `Set`, `Append` |
| 2.4.12 | `Accept`, `Accepts`, `AcceptsLanguages`, `AcceptsCharsets`, `AcceptsEncodings` |
| 2.4.13 | `Attachment`, `Download` — dosya indirme |
| 2.4.14 | `SendFile` — byte-range, güvenli dosya sunumu |
| 2.4.15 | `SendStream`, `SendStreamWriter`, **buffered streaming** |
| 2.4.16 | **`SendEarlyHints`** (HTTP 103) |
| 2.4.17 | `Redirect` — yeni redirect API |
| 2.4.18 | `Locals` / `GetRespHeader` / `Set` / `Vary` |
| 2.4.19 | `FullPath`, `Route`, `OriginalURL`, `BaseURL` |
| 2.4.20 | `OverrideParam` — parametre geçersiz kılma |
| 2.4.21 | `GetBytes` / `GetString` — immutable buffer yardımcıları |
| 2.4.22 | **Değer gizleme (redact)** — hassas veri maskeleme |
| 2.4.23 | `Drop()` — sessiz bağlantı kapatma |
| 2.4.24 | `End()` — yanıtı sonlandır |
| 2.4.25 | **`NewWithCustomCtx`** — özel context sınıfı |
| 2.4.26 | `Is`, `Ip`, `IPs`, `Hostname`, `Protocol`, `Secure`, `XHR` |
| 2.4.27 | `Fresh`, `Stale`, `ETag` — önbellek kontrolü |

### Modül 2.5 — Request Binding 🟡

| # | Konu |
|---|------|
| 2.5.1 | `c.Bind()` — JSON, XML, CBOR, MsgPack, form, query, header, cookie, URI |
| 2.5.2 | Struct tag'leri: `json`, `form`, `query`, `params`, `reqHeader`, `cookie` |
| 2.5.3 | Embedded struct binding |
| 2.5.4 | Multipart form ve **dosya binding** |
| 2.5.5 | `Bind.All()` — tüm kaynaklardan tek seferde |
| 2.5.6 | `Bind.Query` / `Bind.Body` / `Bind.URI` ayrı metodlar |
| 2.5.7 | **Custom binder**: `RegisterCustomBinder` |
| 2.5.8 | `XMLDecoder` config — 3. parti XML kütüphanesi |
| 2.5.9 | Validation: `go-playground/validator` entegrasyonu |
| 2.5.10 | `sync.Pool` ile binding performansı |

### Modül 2.6 — App State ve Services 🟡

| # | Konu |
|---|------|
| 2.6.1 | **`app.State()`** — uygulama geneli durum |
| 2.6.2 | **`SharedState`** — prefork-safe, çoklu process durum |
| 2.6.3 | `SetJSON`, `GetJSON`, `SetMsgPack`, `SetCBOR`, `SetXML` |
| 2.6.4 | `SharedStorage` ve `SharedStatePrefix` |
| 2.6.5 | **`Services`** — bağımlılık ve yaşam döngüsü yönetimi |
| 2.6.6 | Service bağımlılıkları (`DependsOn`) |
| 2.6.7 | `OnInit`, `OnStart`, `OnStop` hook'ları |

### Modül 2.7 — Fiber HTTP Client 🟡

| # | Konu |
|---|------|
| 2.7.1 | `fiber.AcquireClient()` / `ReleaseClient()` |
| 2.7.2 | GET/POST/PUT/DELETE istekleri |
| 2.7.3 | Header, query, body, timeout ayarları |
| 2.7.4 | **Streaming response body** |
| 2.7.5 | **HostClient** ve **LBClient** — yük dengeleme |
| 2.7.6 | Mevcut fasthttp client'tan oluşturma |
| 2.7.7 | Iterator metodları (Go 1.23+ `range`) |
| 2.7.8 | **Retry addon** — otomatik yeniden deneme |
| 2.7.9 | `DialDualStack` — IPv6 desteği |

### Modül 2.8 — Storage Interface ve Driver'lar 🟡

| # | Konu |
|---|------|
| 2.8.1 | `fiber.Storage` arayüzü |
| 2.8.2 | Redis, PostgreSQL, MySQL, MongoDB, SQLite |
| 2.8.3 | Memcache, S3, DynamoDB, etcd, NATS, Badger, ClickHouse |
| 2.8.4 | Storage + session/cache/limiter entegrasyonu |
| 2.8.5 | `context.Context` destekli storage metodları |

### Modül 2.9 — View Engine (Şablon) 🟡

| # | Konu |
|---|------|
| 2.9.1 | View engine konfigürasyonu |
| 2.9.2 | HTML, Django, Handlebars, Pug, Jet, Mustache, Ace, Amber, Slim |
| 2.9.3 | `ReloadViews()` — hot-reload |
| 2.9.4 | `c.Render()` — şablon render |

### Modül 2.10 — Extractors Paketi 🟡

| # | Konu |
|---|------|
| 2.10.1 | Extractor pattern nedir? |
| 2.10.2 | Header, cookie, query, form extractor'ları |
| 2.10.3 | Metadata ve güvenlik doğrulaması |
| 2.10.4 | Session ve KeyAuth'ta extractor kullanımı |

**Bölüm 2 sonu kontrol listesi:** Route tanımlayabiliyor musun? JSON bind edip response dönebiliyor musun? Middleware zinciri kurabiliyor musun?

---

## Bölüm 3 — Middleware ve Güvenlik (Tam Katalog)

> Her middleware için: ne işe yarar → ne zaman kullanılır → minimal örnek → sık hata

### Modül 3.1 — Middleware Temelleri 🟢

| # | Konu |
|---|------|
| 3.1.1 | Middleware kavramı — "araya giren fonksiyon" analojisi |
| 3.1.2 | `c.Next()` — zinciri devam ettir |
| 3.1.3 | Global, grup ve route bazlı middleware |
| 3.1.4 | Middleware sıralaması — neden önemli? (Logger → Auth → Handler) |
| 3.1.5 | Özel middleware yazma — adım adım |
| 3.1.6 | Middleware'den veri okuma — `c.Locals()` pattern |
| 3.1.7 | v3'te middleware verisine erişim değişikliği |

### Modül 3.2 — Temel Middleware'ler (Her Biri Ayrı Ders) 🟢→🟡

| # | Middleware | Konular |
|---|------------|---------|
| 3.2.1 | **Logger** | Formatlar, `Skip`, `AllLogger`, `ForceColors`, predefined formats |
| 3.2.2 | **Recover** | Panic kurtarma, özel error handler |
| 3.2.3 | **RequestID** | `X-Request-ID`, context desteği, header doğrulama |
| 3.2.4 | **ResponseTime** | `X-Response-Time` başlığı |
| 3.2.5 | **CORS** | Origin, credentials, preflight, private network, `null` origin |
| 3.2.6 | **Helmet** | XSS, clickjacking, HSTS, CSP |
| 3.2.7 | **Compress** | gzip, brotli, **zstd**, CBOR encoding |
| 3.2.8 | **ETag** | Koşullu istek, 304 Not Modified |
| 3.2.9 | **Favicon** | `MaxBytes` limiti |
| 3.2.10 | **EnvVar** | Ortam değişkeni enjekte etme |
| 3.2.11 | **Redirect** | HTTPS yönlendirme, trailing slash |
| 3.2.12 | **Pprof** | Profil endpoint'leri (`/debug/pprof`) |

### Modül 3.3 — Güvenlik ve Kimlik Doğrulama 🟡→🔴

| # | Middleware | Konular |
|---|------------|---------|
| 3.3.1 | **BasicAuth** | Hash'li parola, RFC 7617, `HeaderLimit` |
| 3.3.2 | **KeyAuth** | API key, custom `KeyLookup`, RFC 6750, extractor |
| 3.3.3 | **CSRF** | Token, cookie, `Sec-Fetch-Site`, subdomain wildcard |
| 3.3.4 | **EncryptCookie** | Cookie şifreleme, key length, cookie name auth |
| 3.3.5 | **Session** | Oturum yönetimi, storage driver, `Keys()`, handler rewrite |
| 3.3.6 | **Idempotency** | Tekrarlanan POST koruması |
| 3.3.7 | **EarlyData** | TLS 0-RTT early data kontrolü |
| 3.3.8 | **JWT** | `gofiber/contrib/jwt` — token oluşturma ve doğrulama |
| 3.3.9 | **Paseto** | `gofiber/contrib/paseto` — alternatif token |
| 3.3.10 | **Casbin** | `gofiber/contrib/casbin` — RBAC/ABAC yetkilendirme |

### Modül 3.4 — Performans ve Altyapı Middleware'leri 🟡

| # | Middleware | Konular |
|---|------------|---------|
| 3.4.1 | **Cache** | Yanıt önbellekleme, invalidation, storage driver |
| 3.4.2 | **Limiter** | Rate limiting, `ExpirationFunc`, `Max`, header kontrolü |
| 3.4.3 | **Timeout** | İstek zaman aşımı, context cancel |
| 3.4.4 | **Proxy** | Reverse proxy, `TrustProxy`, `KeepConnectionHeader` |
| 3.4.5 | **Healthcheck** | Liveness, readiness, **startup probe** |
| 3.4.6 | **Monitor** | Canlı metrik dashboard |
| 3.4.7 | **Static / Filesystem** | `io/fs`, embed, güvenlik, `MaxAge` |
| 3.4.8 | **SSE** | Server-Sent Events — gerçek zamanlı akış |
| 3.4.9 | **Adaptor** | net/http ↔ Fiber, `BodyStream`, local context |
| 3.4.10 | **Circuit Breaker** | `gofiber/contrib/circuitbreaker` — devre kesici |

### Modül 3.5 — Contrib Paketleri (Fiber Ekosistemi) 🔴

| # | Paket | Konu |
|---|-------|------|
| 3.5.1 | **otelfiber** | OpenTelemetry tracing |
| 3.5.2 | **fiberzap / fiberzerolog** | Zap/Zerolog entegrasyonu |
| 3.5.3 | **swagger** | OpenAPI/Swagger dokümantasyonu |
| 3.5.4 | **websocket** | WebSocket gerçek zamanlı iletişim |
| 3.5.5 | **socketio** | Socket.io protokolü |
| 3.5.6 | **i18n** | Çoklu dil desteği |
| 3.5.7 | **sentry** | Hata izleme |
| 3.5.8 | **fgprof** | Fine-grained profiling |
| 3.5.9 | **brotli** | Brotli sıkıştırma |

---

## Bölüm 4 — API Geliştirme ve Veritabanı

### Modül 4.1 — Proje Mimarisi 🟡

| # | Konu |
|---|------|
| 4.1.1 | Katmanlı mimari: handler → service → repository → DB |
| 4.1.2 | [Standard Go Project Layout](https://github.com/golang-standards/project-layout) |
| 4.1.3 | `cmd/api/main.go` — giriş noktası |
| 4.1.4 | `internal/` — dışa kapalı paketler |
| 4.1.5 | `pkg/` — paylaşılabilir paketler |
| 4.1.6 | Konfigürasyon: env, `.env`, `config` struct, validation |
| 4.1.7 | Dependency injection — manuel wiring |
| 4.1.8 | `google/wire` veya `uber/fx` (opsiyonel) |
| 4.1.9 | Makefile — `make run`, `make test`, `make build` |
| 4.1.10 | `air` — hot reload geliştirme |

### Modül 4.2 — REST API Tasarımı 🟡

| # | Konu |
|---|------|
| 4.2.1 | REST prensipleri — kaynak, temsil, durumsuzluk |
| 4.2.2 | HTTP durum kodları — ne zaman 200, 201, 400, 401, 403, 404, 409, 422, 500? |
| 4.2.3 | Tutarlı yanıt formatı (envelope): `{ success, data, error, meta }` |
| 4.2.4 | API versiyonlama: `/v1/`, `/v2/` veya header |
| 4.2.5 | Sayfalama: `?page=1&limit=20`, cursor-based pagination |
| 4.2.6 | Filtreleme ve sıralama: `?sort=created_at&order=desc` |
| 4.2.7 | CRUD endpoint'leri — kullanıcı yönetimi örneği |
| 4.2.8 | **ErrorHandler** — merkezi hata yönetimi |
| 4.2.9 | `fiber.NewError`, `fiber.NewErrorf` |
| 4.2.10 | Validation hataları → 422 Unprocessable Entity |
| 4.2.11 | Redirect API ve flash mesajlar |
| 4.2.12 | Content negotiation ve `Accept` header |
| 4.2.13 | HATEOAS temelleri (opsiyonel) |
| 4.2.14 | API dokümantasyonu — Swagger/OpenAPI |

### Modül 4.3 — Veritabanı 🟡→🔴

| # | Konu |
|---|------|
| 4.3.1 | SQL temelleri — SELECT, INSERT, UPDATE, DELETE, JOIN |
| 4.3.2 | PostgreSQL kurulumu (Docker ile) |
| 4.3.3 | `database/sql` + `pgx` — bağlantı, pool |
| 4.3.4 | Migration: `golang-migrate` veya `goose` |
| 4.3.5 | Repository pattern — SQL sorguları |
| 4.3.6 | Transaction: `Begin`, `Commit`, `Rollback` |
| 4.3.7 | `sqlc` — SQL'den tip güvenli Go kodu |
| 4.3.8 | `ent` — schema-first ORM (alternatif) |
| 4.3.9 | Connection pool ayarları |
| 4.3.10 | N+1 sorgu problemi ve çözümü |
| 4.3.11 | Soft delete pattern |
| 4.3.12 | Index ve sorgu optimizasyonu (temel) |

### Modül 4.4 — Redis ve Önbellekleme 🟡

| # | Konu |
|---|------|
| 4.4.1 | Redis kurulumu (Docker) |
| 4.4.2 | `go-redis` client |
| 4.4.3 | Cache-aside pattern |
| 4.4.4 | Fiber cache middleware + Redis storage |
| 4.4.5 | Session store olarak Redis |
| 4.4.6 | Rate limiter store olarak Redis |
| 4.4.7 | TTL ve invalidation stratejileri |

### Modül 4.5 — Kimlik Doğrulama ve Yetkilendirme (Uçtan Uca) 🔴

| # | Konu |
|---|------|
| 4.5.1 | Kayıt (register) — parola hash (bcrypt/argon2) |
| 4.5.2 | Giriş (login) — JWT token üretimi |
| 4.5.3 | Token yenileme (refresh token) |
| 4.5.4 | Middleware ile route koruma |
| 4.5.5 | Rol tabanlı erişim (RBAC) — admin/user |
| 4.5.6 | Kaynak bazlı yetkilendirme |
| 4.5.7 | API key yönetimi |
| 4.5.8 | OAuth2 temelleri (opsiyonel) |

### Modül 4.6 — Dosya İşlemleri 🟡

| # | Konu |
|---|------|
| 4.6.1 | Multipart upload — `c.Bind()` ile dosya |
| 4.6.2 | Dosya boyutu limiti |
| 4.6.3 | MIME type doğrulama |
| 4.6.4 | Güvenli dosya adı (path traversal koruması) |
| 4.6.5 | S3/MinIO ile dosya depolama |
| 4.6.6 | `SendFile` ile dosya sunumu |

---

## Bölüm 5 — İleri Seviye Go + Fiber

### Modül 5.1 — Performans ve Ölçekleme 🔴

| # | Konu |
|---|------|
| 5.1.1 | Fiber benchmark — `go test -bench` |
| 5.1.2 | `pprof` middleware — CPU/memory analizi |
| 5.1.3 | **Prefork** modu (`EnablePrefork`) |
| 5.1.4 | **SharedState** ile prefork-safe durum |
| 5.1.5 | `Immutable` config — bellek kopyalama |
| 5.1.6 | `sync.Pool` — Fiber'ın dahili kullanımı |
| 5.1.7 | **Buffered streaming** — büyük dosya/yanıt |
| 5.1.8 | Connection pooling ve keep-alive |
| 5.1.9 | Load testing: `k6`, `vegeta` |
| 5.1.10 | Go 1.26 SIMD — vektör işlemleri (deneysel) |

### Modül 5.2 — TLS, Ağ ve Dinleme 🔴

| # | Konu |
|---|------|
| 5.2.1 | `ListenConfig` — tüm alanlar |
| 5.2.2 | TLS manuel yapılandırma — `TLSConfig` |
| 5.2.3 | **AutoTLS / ACME** — Let's Encrypt otomatik sertifika |
| 5.2.4 | TLS minimum versiyon (`TLSMinVersion`) |
| 5.2.5 | Mutual TLS (mTLS) |
| 5.2.6 | **UNIX socket** — `NetworkUnix`, `UnixSocketFileMode` |
| 5.2.7 | **TrustedOrigins** — `https://*.example.com` |
| 5.2.8 | Proxy arkasında çalışma — `X-Forwarded-*` |
| 5.2.9 | **Graceful shutdown** — `ShutdownWithContext`, timeout |
| 5.2.10 | **SendEarlyHints** (HTTP 103) |

### Modül 5.3 — Gözlemlenebilirlik (Observability) 🔴

| # | Konu |
|---|------|
| 5.3.1 | Yapılandırılmış loglama — `slog` + Fiber logger |
| 5.3.2 | Log seviyeleri ve correlation ID |
| 5.3.3 | **OpenTelemetry** — trace, metric, log |
| 5.3.4 | Prometheus metrik endpoint'i |
| 5.3.5 | Grafana dashboard (temel) |
| 5.3.6 | Dağıtık izleme (distributed tracing) |
| 5.3.7 | Sentry ile hata raporlama |
| 5.3.8 | Go 1.26 goroutine leak profili |

### Modül 5.4 — Gerçek Zamanlı İletişim 🔴

| # | Konu |
|---|------|
| 5.4.1 | SSE (Server-Sent Events) — tek yönlü akış |
| 5.4.2 | WebSocket — çift yönlü iletişim |
| 5.4.3 | Socket.io — event-based iletişim |
| 5.4.4 | Chat uygulaması örneği |
| 5.4.5 | Bildirim sistemi örneği |

### Modül 5.5 — Arka Plan İşleri (Background Jobs) 🔴

| # | Konu |
|---|------|
| 5.5.1 | Goroutine ile basit job |
| 5.5.2 | Worker pool pattern |
| 5.5.3 | `context` ile job iptali |
| 5.5.4 | Cron job: `robfig/cron` |
| 5.5.5 | Message queue: NATS / RabbitMQ (giriş) |
| 5.5.6 | Email gönderme job'u örneği |

---

## Bölüm 6 — Test, Kalite ve CI/CD

| # | Konu | Seviye |
|---|------|--------|
| 6.1 | `app.Test()` ve **TestConfig** — sunucu olmadan test | 🟡 |
| 6.2 | Test timeout ve `-race` bayrağı | 🟡 |
| 6.3 | Handler birim testi — örneklerle | 🟡 |
| 6.4 | Middleware birim testi | 🟡 |
| 6.5 | Service katmanı testi — mock repository | 🟡 |
| 6.6 | Integration test — testcontainers + PostgreSQL | 🔴 |
| 6.7 | HTTP test — `httptest` + Fiber | 🟡 |
| 6.8 | E2E test stratejisi | 🔴 |
| 6.9 | Test coverage hedefi (%80+) | 🟡 |
| 6.10 | Mock desenleri — interface mock | 🟡 |
| 6.11 | Fuzzing (`go test -fuzz`) | 🔴 |
| 6.12 | Benchmark test — handler performansı | 🔴 |
| 6.13 | `golangci-lint` yapılandırması | 🟡 |
| 6.14 | Pre-commit hook — format + lint + test | 🟡 |
| 6.15 | GitHub Actions CI pipeline | 🔴 |
| 6.16 | Dependabot / `govulncheck` — güvenlik taraması | 🔴 |

---

## Bölüm 7 — Üretim Ortamına Hazırlık

| # | Konu | Seviye |
|---|------|--------|
| 7.1 | 12-factor app prensipleri | 🟡 |
| 7.2 | Dockerfile — multi-stage build, distroless | 🔴 |
| 7.3 | `.dockerignore` ve image boyutu optimizasyonu | 🔴 |
| 7.4 | Docker Compose — API + PostgreSQL + Redis | 🔴 |
| 7.5 | Ortam ayrımı: dev / staging / prod | 🔴 |
| 7.6 | Secret yönetimi — env, Vault, Docker secrets | 🔴 |
| 7.7 | Health check — liveness, readiness, startup | 🔴 |
| 7.8 | Kubernetes temelleri — Deployment, Service, Ingress | 🔴 |
| 7.9 | Horizontal Pod Autoscaler (HPA) | 🏆 |
| 7.10 | Log rotasyonu ve merkezi log (Loki/ELK) | 🔴 |
| 7.11 | Rate limiting ve DDoS koruması | 🔴 |
| 7.12 | OWASP API Security Top 10 checklist | 🔴 |
| 7.13 | Go 1.26 post-quantum TLS | 🔴 |
| 7.14 | `GOMAXPROCS`, resource limit, ulimit | 🔴 |
| 7.15 | Zero-downtime deployment stratejisi | 🏆 |
| 7.16 | Backup ve disaster recovery (temel) | 🔴 |

---

## Bölüm 8 — Capstone Proje: TaskFlow API

> 🏆 Tüm eğitimin pratiğe döküldüğü tam proje. Adım adım birlikte inşa edilecek.

| # | Konu |
|---|------|
| 8.1 | Proje tanımı, gereksinimler, kullanıcı hikayeleri |
| 8.2 | Mimari diyagram ve ER şeması |
| 8.3 | Proje iskeleti oluşturma |
| 8.4 | PostgreSQL migration'ları |
| 8.5 | Config ve environment yönetimi |
| 8.6 | Kullanıcı kayıt/giriş (JWT + refresh token) |
| 8.7 | RBAC — admin, member, viewer rolleri |
| 8.8 | Workspace (çalışma alanı) CRUD |
| 8.9 | Task (görev) CRUD + durum makinesi (todo → doing → done) |
| 8.10 | Etiket (label) ve filtreleme |
| 8.11 | Yorum (comment) sistemi |
| 8.12 | Dosya eki yükleme (S3/MinIO) |
| 8.13 | Bildirim sistemi (SSE) |
| 8.14 | Email bildirimi (background job) |
| 8.15 | Rate limiting + cache + CORS + CSRF |
| 8.16 | Audit log — kim ne yaptı? |
| 8.17 | OpenAPI/Swagger dokümantasyonu |
| 8.18 | Unit + integration test suite |
| 8.19 | GitHub Actions CI |
| 8.20 | Docker Compose ile çalıştırma |
| 8.21 | Performans benchmark ve optimizasyon |
| 8.22 | Kubernetes manifest'leri (bonus) |
| 8.23 | v2 → v3 geçiş senaryosu (bonus) |

---

## Bölüm 9 — Uzmanlık ve Mimari

> 🏆 Senior seviye konular — mimari kararlar, trade-off'lar, gerçek dünya senaryoları

| # | Konu |
|---|------|
| 9.1 | Monolith vs mikroservis — ne zaman hangisi? |
| 9.2 | API Gateway pattern |
| 9.3 | Event-driven architecture — NATS, Pub/Sub |
| 9.4 | CQRS temelleri |
| 9.5 | Multi-tenant mimari |
| 9.6 | Plugin/extension mimarisi |
| 9.7 | Feature flag yönetimi |
| 9.8 | Blue-green ve canary deployment |
| 9.9 | Chaos engineering temelleri |
| 9.10 | gRPC + Fiber birlikte kullanım |
| 9.11 | GraphQL gateway (opsiyonel) |
| 9.12 | Kod inceleme (code review) kültürü |
| 9.13 | Teknik borç yönetimi |
| 9.14 | Performans bütçesi (performance budget) |
| 9.15 | Güvenlik denetimi (security audit) checklist |
| 9.16 | Kapasite planlama (capacity planning) |
| 9.17 | İleri düzey debugging — race, deadlock, memory leak |
| 9.18 | Go runtime tuning — GC, GOGC, GOMEMLIMIT |
| 9.19 | Fiber kaynak kodunu okuma rehberi |
| 9.20 | Açık kaynak katkısı — Fiber'a PR gönderme |

---

## Ekler

| # | Konu |
|---|------|
| A | Go 1.26.4 sürüm notları özeti |
| B | Fiber v3 API migration referansı (v2 → v3 tam tablo) |
| C | Middleware karar ağacı — hangi middleware ne zaman? |
| D | HTTP durum kodu rehberi (örneklerle) |
| E | Proje klasör yapısı şablonu (kopyala-yapıştır) |
| F | `.env` örnek dosyası |
| G | `docker-compose.yml` şablonu |
| H | `Makefile` şablonu |
| I | `.golangci.yml` şablonu |
| J | GitHub Actions CI şablonu |
| K | Faydalı kaynaklar ve dokümantasyon linkleri |
| L | Sık karşılaşılan hatalar ve çözümleri (50+ madde) |
| M | Terimler sözlüğü (TR/EN) — 100+ terim |
| N | Postman collection şablonu |
| O | Mini quiz cevap anahtarı |
| P | Ödev projeleri listesi (20 küçük proje) |

---

## Kapsam Kontrol Listesi (Tüm Özellikler)

Aşağıdaki tablo, eğitimin **hiçbir özelliği atlamadığını** doğrulamak içindir.

### Go 1.26.4 — Dil ve Runtime

| Özellik | Bölüm |
|---------|-------|
| `new(expr)` | 1.4.1 |
| Özyinelemeli generic tipler | 1.4.2 |
| `errors.AsType` | 1.4.3, 1.5.7 |
| Green Tea GC | 1.8.1 |
| cgo %30 hız artışı | 1.8.4 |
| Stack slice allocation | 1.8.5 |
| `io.ReadAll` 2x hız | 1.8.7 |
| `go fix` modernizasyon | 1.10.7 |
| `simd/archsimd` (deneysel) | 1.8.8 |
| `runtime/secret` (deneysel) | 1.8.9 |
| Goroutine leak profili | 1.6.13 |
| `crypto/hpke` | 1.9.4 |
| Post-quantum TLS | 1.9.3, 7.13 |
| `testing/cryptotest` | 1.9.7 |
| `log/slog` multi-handler | 1.7.11 |
| Test artifact | 1.10.6 |
| `go mod init` sürüm davranışı | 1.10.12 |
| `pprof` flame graph default | 1.8.11 |

### Fiber v3 — App ve Core

| Özellik | Bölüm |
|---------|-------|
| `Ctx` arayüzü | 2.4.1 |
| `NewWithCustomCtx` | 2.4.25 |
| `ListenConfig` | 2.1.7 |
| AutoTLS / ACME | 5.2.3 |
| UNIX socket | 5.2.6 |
| Hooks (Pre/Post Startup/Shutdown) | 2.2 |
| `State` / `SharedState` | 2.6 |
| `Services` | 2.6.5 |
| `RegisterCustomConstraint` | 2.3.6 |
| `RegisterCustomBinder` | 2.5.7 |
| `RouteChain` / `Route` | 2.3.8–2.3.9 |
| Domain routing | 2.3.11 |
| Named routes + URL | 2.3.10 |
| 17 handler tipi uyumu | 2.3.17 |
| `SendEarlyHints` | 2.4.16 |
| `SendStreamWriter` | 2.4.15 |
| Buffered streaming | 2.4.15, 5.1.7 |
| `Drop()` / `End()` | 2.4.23–2.4.24 |
| Generic helpers | 2.4.8 |
| `Bind.All()` | 2.5.5 |
| Extractors paketi | 2.10 |
| Redirect API | 2.4.17 |
| HTTP Client (LBClient, HostClient) | 2.7 |
| Retry addon | 2.7.8 |
| Storage interface + 15+ driver | 2.8 |
| 9 view engine | 2.9 |
| `ReloadViews()` | 2.9.3 |
| `NewErrorf` | 4.2.9 |
| `GetBytes` / `GetString` | 2.4.21 |
| Cookie CHIPS / Partitioned | 2.4.7 |
| `ExpireCookie` | 2.4.6 |
| `fiber migrate --to v3` | 2.1.10 |
| Prefork | 5.1.3 |
| TrustedOrigins | 5.2.7 |
| Msgpack / CBOR | 2.4.10 |
| `OverrideParam` | 2.4.20 |
| Redact values | 2.4.22 |
| `FullPath()` | 2.4.19 |
| `XMLDecoder` | 2.5.8 |
| `TestConfig` | 6.1 |
| `Immutable` config | 2.1.6 |
| `EnablePrintRoutes` | 2.1.5 |

### Fiber v3 — Tüm Middleware'ler

| Middleware | Bölüm |
|------------|-------|
| Logger | 3.2.1 |
| Recover | 3.2.2 |
| RequestID | 3.2.3 |
| ResponseTime | 3.2.4 |
| CORS | 3.2.5 |
| Helmet | 3.2.6 |
| Compress | 3.2.7 |
| ETag | 3.2.8 |
| Favicon | 3.2.9 |
| EnvVar | 3.2.10 |
| Redirect | 3.2.11 |
| Pprof | 3.2.12 |
| BasicAuth | 3.3.1 |
| KeyAuth | 3.3.2 |
| CSRF | 3.3.3 |
| EncryptCookie | 3.3.4 |
| Session | 3.3.5 |
| Idempotency | 3.3.6 |
| EarlyData | 3.3.7 |
| Cache | 3.4.1 |
| Limiter | 3.4.2 |
| Timeout | 3.4.3 |
| Proxy | 3.4.4 |
| Healthcheck | 3.4.5 |
| Monitor | 3.4.6 |
| Static/Filesystem | 3.4.7 |
| SSE | 3.4.8 |
| Adaptor | 3.4.9 |

### Fiber Contrib Paketleri

| Paket | Bölüm |
|-------|-------|
| JWT | 3.3.8 |
| Paseto | 3.3.9 |
| Casbin | 3.3.10 |
| OpenTelemetry | 3.5.1 |
| Zap/Zerolog | 3.5.2 |
| Swagger | 3.5.3 |
| WebSocket | 3.5.4 |
| Socket.io | 3.5.5 |
| i18n | 3.5.6 |
| Sentry | 3.5.7 |
| Circuit Breaker | 3.4.10 |

---

## Süre Tablosu

| Aşama | Bölümler | Ders sayısı | Tahmini süre |
|-------|----------|-------------|--------------|
| 🟢 Temel | 0 → 1 → 2 | ~120 ders | ~25–30 saat |
| 🟡 Orta | 3 → 4 | ~80 ders | ~20–25 saat |
| 🔴 İleri | 5 → 6 → 7 | ~60 ders | ~15–20 saat |
| 🏆 Uzman | 8 → 9 | ~45 ders | ~15–20 saat |
| **Toplam** | 0–9 | **~305 ders** | **~75–95 saat** |

> Günlük 2 saat çalışma ile ~2–3 ayda tamamlanır.  
> Günlük 4 saat ile ~1–1.5 ay.

---

## Kaynaklar

### Resmi Dokümantasyon
- [Go 1.26 Release Notes](https://go.dev/doc/go1.26)
- [Go Tour (İnteraktif)](https://go.dev/tour/)
- [Effective Go](https://go.dev/doc/effective_go)
- [Fiber v3 — What's New](https://docs.gofiber.io/whats_new)
- [Fiber v3.0.0 Release](https://github.com/gofiber/fiber/releases/tag/v3.0.0)
- [Fiber Resmi Dokümantasyon](https://docs.gofiber.io/)
- [Fiber Middleware Kataloğu](https://docs.gofiber.io/middleware/)
- [Fiber Contrib Paketleri](https://github.com/gofiber/contrib)

### Topluluk
- [Go Türkiye Telegram](https://t.me/go_tr)
- [Gopher Türkiye](https://twitter.com/gopherturkiye)
- [Serhan KARAKOÇ — GitHub](https://github.com/serhankarakoc)

---

**Serhan KARAKOÇ**  
[GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
