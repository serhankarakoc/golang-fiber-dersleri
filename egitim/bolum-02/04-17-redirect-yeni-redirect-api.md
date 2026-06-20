# Ders 2.4.17 — Redirect — yeni redirect API

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.16

---

## 1. Bu Nedir?

Fiber v3 redirect API'si `Redirect().To()`, status seçimi ve relative/absolute URL kurallarını netleştirir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

302/301/307/308 semantiği SEO ve form POST davranışını etkiler.
Eski string-only redirect API'si migration'da karışıklık yaratıyordu.

---

## 3. Nasıl Yapılır?

```go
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
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-4-17 -Force
cd alistirmalar/ders-2-4-17
go mod init ders-2-4-17
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **yeni redirect API** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| POST redirect'te 302 kullanmak | 303 veya 307/308 ihtiyaca göre seç |
| Open redirect — kullanıcı URL'sine yönlendirme | Whitelist domain kontrolü ekle |

---

## 6. Mini Quiz

**S1:** Kalıcı taşınma hangi status?

**S2:** 303 ne zaman?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** 301 Moved Permanently
**C2:** POST sonrası GET ile sonuç sayfasına gitmek için

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Legacy URL map'i ile 301 redirect tablosu kur; en az 5 eski path yönlendir.

---

## Sonraki Ders

→ [Ders 2.4.18 — Locals ve Vary](04-18-locals-getrespheader-set-vary.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
