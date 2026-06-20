# Ders 9.19 — Fiber Kaynak Kodunu Okuma Rehberi

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Bölüm 2 + 8

---

## 1. Bu Nedir?

**Fiber v3**, Go'da Express benzeri HTTP framework. Kaynak kodu okumak:

- Middleware zincirini anlamak
- Performans kararlarını görmek
- Bug/PR için root cause bulmak
- Framework'ü extend etmek

Repo: https://github.com/gofiber/fiber
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- "Neden `Bind().Body` böyle çalışıyor?" sorusu
- Custom middleware yazarken lifecycle bilgisi
- Contributor olma yolu (9.20)
- Senior seviye derinlik

---

## 3. Nasıl Yapılır?

### Klasör yapısı (v3)

```
fiber/
├── app.go          # Fiber struct, route, listen
├── ctx.go          # Ctx interface, request/response
├── router.go       # Radix tree routing
├── bind.go         # Body/query/param binding
├── middleware/     # Resmi middleware'ler
└── internal/       # Low-level HTTP (fasthttp tabanlı)
```

### Okuma sırası (önerilen)

1. `app.go` → `New()`, `Get()`, `Use()`, `Listen()`
2. `router.go` → route eşleme nasıl?
3. `ctx.go` → `Next()`, `JSON()`, `Bind()`
4. `middleware/logger` → middleware pattern örneği

### Middleware zinciri

```go
// Basitleştirilmiş akış
func (app *App) handler(ctx Ctx) error {
    ctx.index = 0
    return ctx.Next() // ilk middleware
}

func (ctx *DefaultCtx) Next() error {
    ctx.index++
    if ctx.index < len(ctx.routeHandlers) {
        return ctx.routeHandlers[ctx.index](ctx)
    }
    return nil
}
```

### Route matching — radix tree

Fiber v3 radix tree kullanır (parametric route: `/users/:id`).

```
/users/
  :id → handler
  profile → handler (static öncelikli)
```

### Bind akışı

```go
// bind.go — Body JSON parse
func (b *Bind) Body(out any) error {
    return b.ctx.Bind().Body(out) // decoder, content-type check
}
```

### Debug için lokal clone

```powershell
git clone https://github.com/gofiber/fiber.git
cd fiber
go test ./... -run TestRouter -v
```

### IDE navigation

```go
import "github.com/gofiber/fiber/v3"
// Ctrl+click App.Listen → app.go'ya git
```

### Okuma notları şablonu

```markdown
## app.go Listen()
- fasthttp server başlatır
- Prefork opsiyonel
- ErrorHandler default veya custom
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Fiber repo clone; `app.go` Readme'den başla.
2. `ctx.Next()` akışını diyagramla çiz.
3. Kendi Auth middleware'in ile Fiber middleware karşılaştır.
4. Bir GitHub issue oku; ilgili kaynak kod satırını bul.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Tüm repo'yu okumaya çalışmak | Soru odaklı oku |
| v2 kaynak kodu ile v3 karıştırmak | Branch/tag kontrol |
| internal/ detayına takılıp çıkamamak | Public API yeterli başlangıç |
| Test okumamak | `*_test.go` kullanım örneği |
| fasthttp bilmeden ctx | fasthttp RequestCtx kavramı |

---

## 6. Mini Quiz

**S1:** Fiber routing algoritması?

**S2:** Middleware sırası nasıl belirlenir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Radix tree (compressed trie).

**C2:** `app.Use()` ve route registration sırası; önce global, sonra route-specific.

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`notlarim/fiber-source-notes.md` — 5 fonksiyon analizi (Listen, Next, Bind.Body, router match, ErrorHandler).

---

## Sonraki Ders

→ [Ders 9.20 — Açık kaynak katkısı: Fiber'a PR gönderme](09-20-acik-kaynak-katkisi-fibera-pr-gonderme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
