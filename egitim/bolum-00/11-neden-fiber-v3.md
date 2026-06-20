# Ders 0.11 — Neden Fiber v3?

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 0.10

---

## 1. Bu Nedir?

**Fiber v3**, Go ile **web sunucusu ve REST API** yazmak için kullanılan bir **framework**'tür (çatı / iskelet).

Günlük hayat analojisi:

> **Go** = ham malzeme (un, yumurta, süt)  
> **net/http** = temel tarif kitabı (ekmek yaparsın ama her şeyi sıfırdan ölçersin)  
> **Fiber** = profesyonel fırın seti — kalıplar, hazır soslar, zamanlayıcı; **Express.js** kullananlara tanıdık hissettirir

Fiber, [fasthttp](https://github.com/valyala/fasthttp) kütüphanesi üzerine kuruludur. Standart `net/http`'e göre daha yüksek throughput hedefler; API geliştirmeyi kolaylaştıran hazır araçlar sunar.

```
HTTP İsteği  →  Fiber middleware zinciri  →  Route handler  →  JSON yanıt
                     (CORS, log, auth...)
```

---

## 2. Neden Lazım?

Ders 0.5–0.8'de HTTP, JSON, REST ve Postman öğrendin. Go dilini seçtik (0.9–0.10). Şimdi **bu istekleri karşılayacak sunucuyu** nasıl yazacağız?

| Seçenek | Artı | Eksi |
|---------|------|------|
| Sadece `net/http` | Standart kütüphane, ek bağımlılık yok | Daha fazla boilerplate |
| **Fiber v3** | Express benzeri API, hızlı, zengin middleware | Ek bağımlılık, fasthttp farkları |
| Gin, Echo | Popüler alternatifler | Bu eğitim Fiber v3 odaklı |

**Fiber v3'ü seçiyoruz çünkü:**

1. **Öğrenmesi kolay** — `app.Get()`, `app.Post()`, middleware zinciri tanıdık
2. **Performans** — fasthttp tabanı; yüksek trafik senaryolarına uygun
3. **v3 yenilikleri** — `Ctx` arayüzü, gelişmiş binding, generic helpers
4. **Middleware ekosistemi** — CORS, JWT, rate limit, cache hazır
5. **Eğitim materyali** — Tüm ileri dersler Fiber v3 üzerine kurulu

---

## 3. Nasıl Yapılır?

### Minimal Fiber v3 sunucusu

```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()

    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba, Fiber v3!")
    })

    app.Get("/health", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "status": "ok",
            "go":     "1.26.4",
        })
    })

    app.Listen(":3000")
}
```

Satır satır:

| Satır | Anlam |
|-------|-------|
| `fiber.New()` | Uygulama örneği oluştur |
| `app.Get("/", ...)` | GET `/` isteğine handler bağla |
| `fiber.Ctx` | İstek/yanıt bağlamı (v3'te **interface**) |
| `c.SendString(...)` | Düz metin yanıt |
| `c.JSON(...)` | JSON yanıt (Ders 0.6'daki format) |
| `app.Listen(":3000")` | 3000 portunda dinle |

### Express.js ile benzerlik

| Express (Node) | Fiber v3 (Go) |
|----------------|---------------|
| `const app = express()` | `app := fiber.New()` |
| `app.get('/', handler)` | `app.Get("/", handler)` |
| `app.use(middleware)` | `app.Use(middleware)` |
| `req, res` | `c fiber.Ctx` |
| `res.json({})` | `c.JSON(fiber.Map{})` |
| `next()` | `c.Next()` |

### Fiber v3 öne çıkan özellikler

| Özellik | Açıklama |
|---------|----------|
| **Ctx arayüzü** | Test edilebilirlik; mock context yazılabilir |
| **Binding** | `c.Bind()` ile JSON, form, query → struct |
| **Generic helpers** | Tip güvenli yardımcılar (v3) |
| **Middleware** | 30+ resmi middleware (CORS, compress, logger…) |
| **context.Context** | Go standart context ile entegrasyon |

### Binding örneği (ileride sık kullanacaksın)

```go
type CreateTaskRequest struct {
    Title string `json:"title"`
}

app.Post("/tasks", func(c fiber.Ctx) error {
    var req CreateTaskRequest
    if err := c.Bind().Body(&req); err != nil {
        return c.Status(400).JSON(fiber.Map{"error": "geçersiz JSON"})
    }
    // req.Title ile işlem yap...
    return c.Status(201).JSON(req)
})
```

### Popüler middleware örnekleri

| Middleware | Ne yapar? |
|------------|-----------|
| `cors` | Tarayıcı cross-origin isteklerine izin |
| `logger` | İstek loglar |
| `recover` | Panic yakalar, sunucu çökmez |
| `jwt` | Token doğrulama |
| `limiter` | Rate limiting |
| `compress` | Yanıt sıkıştırma |
| `helmet` | Güvenlik header'ları |

Dokümantasyon: [docs.gofiber.io](https://docs.gofiber.io/)

### Fiber vs net/http — kısa tablo

| | net/http | Fiber v3 |
|---|----------|----------|
| Kurulum | Standart | `go get github.com/gofiber/fiber/v3` |
| Routing | Manuel `HandleFunc` | `Get`, `Post`, `Group` |
| JSON | `json.NewEncoder` | `c.JSON()` |
| Middleware | Zincir elle | `app.Use()` |
| Performans | İyi | fasthttp ile çok iyi |

---

## 4. Dene

Henüz Fiber kurmuyoruz (Bölüm 2'de kuracağız). Şimdilik **keşif** yap:

### Adım 1: Dokümantasyon turu

Tarayıcıda aç: [docs.gofiber.io](https://docs.gofiber.io/)

Sol menüden **Guide → Getting Started** oku (5 dakika).

### Adım 2: Middleware listesi

[docs.gofiber.io/middleware](https://docs.gofiber.io/middleware) sayfasına git.

**5 middleware** adı yaz ve her birinin ne işe yaradığını tek kelimeyle not al.

### Adım 3: v3 sayfası

[docs.gofiber.io/whats_new](https://docs.gofiber.io/whats_new) aç.

"v3" ile gelen **3 yenilik** bul ve `notlarim.txt`'ye kaydet.

### Adım 4: REST eşlemesi

Ders 0.7'deki CRUD tablosunu hatırla. Fiber'da nasıl görünür, yaz:

```
GET    /api/v1/tasks      → app.Get(...)
POST   /api/v1/tasks      → app.Post(...)
DELETE /api/v1/tasks/:id  → app.Delete(...)
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "Fiber Go'nun yerine geçer" | Fiber sadece HTTP katmanı; Go dilini öğrenmek zorunlu. |
| "v2 dokümantasyonu okuyorum" | Bu eğitim **v3**; API farkları var (Ders 0.12). |
| "Fiber olmadan Go ile web yazılamaz" | `net/http` ile yazılır; Fiber kolaylık + hız sağlar. |
| "Handler'da `*fiber.Ctx` kullanırım" | v3'te `fiber.Ctx` bir **interface**; pointer değil. |
| "Middleware opsiyonel, atlarım" | Log, recover, CORS üretimde şart; ileride ekleyeceğiz. |
| "Express biliyorum, Go bilmiyorum yeter" | Handler içi iş mantığı Go; Fiber sadece kapı. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Fiber hangi HTTP kütüphanesi üzerine kurulu?

**S2:** `c.Bind().Body(&req)` ne yapar?

**S3:** Fiber v3'te `Ctx` neden interface olarak tasarlandı?

**S4:** `app.Use(middleware)` ne işe yarar?

**S5:** Bu eğitimde API yanıtları hangi formatta? (Ders 0.6 hatırla)

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** fasthttp (valyala/fasthttp).

**C2:** HTTP istek gövdesindeki JSON/form verisini Go struct'ına bağlar (parse eder).

**C3:** Mock/test için sahte context yazılabilir; bağımlılıkları gevşetir.

**C4:** Tüm (veya belirli) route'lara middleware zinciri ekler — log, auth, CORS gibi.

**C5:** JSON.

</details>

---

## 7. Ödev

**Görev 1:** Fiber vs `net/http` — **3 fark** yaz (performans, API ergonomisi, middleware).

**Görev 2:** TaskFlow API için planlanan 4 endpoint'i Fiber route sözdizimiyle yaz:

```
GET  /api/v1/tasks
GET  /api/v1/tasks/:id
POST /api/v1/tasks
DELETE /api/v1/tasks/:id
```

**Görev 3:** [docs.gofiber.io/middleware](https://docs.gofiber.io/middleware) listesinden üretimde mutlaka düşün dediğin **3 middleware** seç ve nedenini bir cümleyle açıkla.

**Başarı kriteri:** Fiber'ı "Express'in Go karşılığı, fasthttp hızında" diye 20 saniyede özetleyebiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 0.12 — Fiber v2 → v3 Geçiş Özeti](12-fiber-v2-v3.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
