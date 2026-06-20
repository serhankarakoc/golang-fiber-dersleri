# Ders 0.12 — Fiber v2 → v3 Geçiş Özeti

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 0.11

---

## 1. Bu Nedir?

**Fiber v3**, v2'nin üzerine inşa edilen **major (büyük) sürüm**dür. Major sürüm = bazı API'ler **kasıtlı olarak değişti**; eski kod doğrudan çalışmayabilir.

Günlük hayat analojisi:

> Telefonun **işletim sistemi büyük güncelleme** aldı (v2 → v3).  
> Eski uygulamaların çoğu çalışır ama bazıları "bu özellik artık farklı menüde" der.  
> **Geçiş rehberi** = eski alışkanlıkları yeni sisteme haritalayan kılavuz.

Bu derste **yeni proje** açacağımız için doğrudan v3 kullanacağız. v2 bilenler veya Stack Overflow'da eski örnek görenler için farkları bilmek şart — yoksa küçük yazım farkları saatlerce hata üretir.

---

## 2. Neden Lazım?

| Durum | Neden bu ders? |
|-------|----------------|
| Sıfırdan başlıyorsun | Doğru v3 kalıplarını ilk günden öğrenirsin |
| v2 örnek kod buldun | Neyi değiştirmen gerektiğini bilirsin |
| Eski tutorial izliyorsun | `*fiber.Ctx` vs `fiber.Ctx` gibi tuzaklara düşmezsin |
| Takım v2'den geçiyor | Migrate aracı ve breaking change listesi rehberin olur |

**Kural:** Bu eğitimde yazdığın her Fiber kodu **v3** olacak. v2 dokümantasyonunu kopyala-yapıştır yapma.

---

## 3. Nasıl Yapılır?

### En kritik breaking changes

| Konu | Fiber v2 | Fiber v3 |
|------|----------|----------|
| **Ctx tipi** | `*fiber.Ctx` (struct pointer) | `fiber.Ctx` (**interface**) |
| **Handler imzası** | `func(c *fiber.Ctx)` | `func(c fiber.Ctx) error` |
| **TLS dinleme** | `app.ListenTLS(...)` | `app.Listen(..., fiber.ListenConfig{TLSConfig: ...})` |
| **Alt uygulama bağlama** | `app.Mount("/api", subApp)` | `app.Use("/api", subApp)` |
| **Prefork** | `fiber.Config{Prefork: true}` | `fiber.ListenConfig{EnablePrefork: true}` |
| **Hata dönüşü** | Bazen `return nil` yeterli | Handler `error` döndürmeli (açık sözleşme) |

### Handler imzası — en sık yapılan hata

**v2 (eski — kullanma):**

```go
app.Get("/", func(c *fiber.Ctx) {
    c.SendString("Merhaba")
})
```

**v3 (doğru):**

```go
app.Get("/", func(c fiber.Ctx) error {
    return c.SendString("Merhaba")
})
```

Farklar:

1. `*fiber.Ctx` → `fiber.Ctx` (pointer yok)
2. Dönüş tipi `error` — Fiber hata yönetimini standartlaştırdı

### TLS — v3 yapılandırması

**v2 (eski):**

```go
app.ListenTLS(":443", "cert.pem", "key.pem")
```

**v3 (yeni):**

```go
import "crypto/tls"

cert, _ := tls.LoadX509KeyPair("cert.pem", "key.pem")
app.Listen(":443", fiber.ListenConfig{
    TLSConfig: &tls.Config{Certificates: []tls.Certificate{cert}},
})
```

### Mount → Use

**v2:**

```go
api := fiber.New()
app.Mount("/api", api)
```

**v3:**

```go
api := fiber.New()
app.Use("/api", api)
```

### Otomatik geçiş aracı

v2 projen varsa Fiber CLI ile migrate edebilirsin:

```powershell
go install github.com/gofiber/cli/fiber@latest
```

Proje klasöründe:

```powershell
fiber migrate --to v3
```

| Adım | Ne yapar? |
|------|-----------|
| Yedek | Değişiklik öncesi dosyaları yedekler |
| AST dönüşümü | Handler imzaları, deprecated API çağrıları güncellenir |
| Manuel kontrol | %100 garanti değil — diff'i incele, test çalıştır |

Detaylı liste: [docs.gofiber.io/whats_new](https://docs.gofiber.io/whats_new)

### go.mod'da v3 doğrulama

```powershell
go list -m github.com/gofiber/fiber/v3
```

Beklenen: `github.com/gofiber/fiber/v3 v3.x.x`

v2 import path (`github.com/gofiber/fiber/v2`) bu eğitimde **kullanılmaz**.

### v2 → v3 kontrol listesi

```
□ Handler: func(c fiber.Ctx) error
□ Import: github.com/gofiber/fiber/v3
□ ListenTLS → Listen + ListenConfig
□ Mount → Use
□ go test ./... yeşil
□ Manuel smoke test (curl/Postman)
```

---

## 4. Dene

### Adım 1: whats_new oku

Tarayıcıda aç: [docs.gofiber.io/whats_new](https://docs.gofiber.io/whats_new)

**Breaking changes** bölümünden 3 madde seç; v2 ve v3 karşılığını tabloya yaz.

### Adım 2: Yanlış vs doğru kartı

`notlarim.txt`:

```
YANLIŞ (v2): func(c *fiber.Ctx)
DOĞRU (v3):  func(c fiber.Ctx) error

YANLIŞ (v2): app.Mount("/api", sub)
DOĞRU (v3):  app.Use("/api", sub)
```

### Adım 3: Stack Overflow simülasyonu

Aşağıdaki v2 kodunu v3'e çevir (kağıt üzerinde):

```go
app.Get("/users", func(c *fiber.Ctx) {
    return c.JSON(fiber.Map{"ok": true})
})
```

Cevabın:

```go
app.Get("/users", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"ok": true})
})
```

### Adım 4: Migrate komutunu not al

Henüz v2 projen yoksa bile komutu kaydet:

```powershell
fiber migrate --to v3
```

İleride işine yarayacak.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| v2 tutorial kopyalayıp v3 projede çalıştırmak | Import path ve Ctx tipi farklı; derleme hatası alırsın. |
| `*fiber.Ctx` kullanmaya devam | v3'te `fiber.Ctx` interface; pointer eski kalıp. |
| `ListenTLS` aramak | v3'te `Listen` + `ListenConfig.TLSConfig`. |
| `Mount` ile alt app bağlamak | v3'te `app.Use` ile mount benzeri bağlama. |
| Migrate sonrası test etmemek | Otomatik araç her edge case'i yakalamaz. |
| "v2/v3 aynı, sürüm fark etmez" | Major sürüm; breaking change var, ciddiye al. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** v3'te handler fonksiyon imzası nasıl olmalı?

**S2:** `app.Mount` yerine v3'te ne kullanılır?

**S3:** v3'te `fiber.Ctx` struct mı interface mi?

**S4:** TLS için v3'te hangi fonksiyon + yapılandırma kullanılır?

**S5:** v2 projeyi v3'e taşımak için CLI komutu nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `func(c fiber.Ctx) error`

**C2:** `app.Use("/yol", subApp)` (veya eşdeğer Use tabanlı bağlama).

**C3:** Interface.

**C4:** `app.Listen` + `fiber.ListenConfig{TLSConfig: ...}`.

**C5:** `fiber migrate --to v3` (Fiber CLI kurulu olmalı).

</details>

---

## 7. Ödev

**Görev:** Aşağıdaki tabloyu **en az 5 satır** ile doldur (ders içindekiler + whats_new'den 2 ek satır).

| v2 kodu / API | v3 karşılığı | Neden değişti? |
|---------------|--------------|----------------|
| `*fiber.Ctx` | | |
| `ListenTLS` | | |
| `Mount` | | |
| | | |
| | | |

**Bonus:** v2 handler örneği yaz, altına v3 karşılığını yaz; ikisini yan yana diff gibi karşılaştır.

**Başarı kriteri:** Bir v2 kod parçası gösterildiğinde Ctx tipi ve error dönüşünü düzeltebiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 0.13 — Geliştirme Ortamı Kurulumu](13-ortam-kurulumu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
