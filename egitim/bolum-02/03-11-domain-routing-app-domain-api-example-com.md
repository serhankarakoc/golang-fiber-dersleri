# Ders 2.3.11 — Domain routing — app.Domain("api.example.com")

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.10

---

## 1. Bu Nedir?

Domain routing, host adına göre farklı route setleri tanımlamayı sağlar.
`api.example.com` ve `admin.example.com` aynı uygulamada ayrılabilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Multi-tenant veya panel/API ayrımı gereken mimarilerde host tabanlı ayrıştırma temiz çözüm sunar.

---

## 3. Nasıl Yapılır?

```go
api := app.Domain("api.example.com")
api.Get("/health", func(c fiber.Ctx) error { return c.SendString("api ok") })

admin := app.Domain("admin.example.com")
admin.Get("/health", func(c fiber.Ctx) error { return c.SendString("admin ok") })
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-3-11 -Force
cd alistirmalar/ders-2-3-11
go mod init ders-2-3-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **app.Domain("api.example.com")** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Host header güvenini kör kabul etmek | Proxy güven katmanını doğru kur |
| Domain route'ları local ortamda test etmemek | hosts dosyası veya curl Host header kullan |

---

## 6. Mini Quiz

**S1:** Domain routing neye göre ayrım yapar?

**S2:** Hangi senaryoda değerlidir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** HTTP Host alanına göre
**C2:** API/admin veya tenant bazlı ayrımlarda

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`api` ve `admin` domainleri için ayrı rate limit politikası uygula.

---

## Sonraki Ders

→ [Ders 2.3.12 — Otomatik HEAD](03-12-otomatik-head-route-get-icin-disableautoregister.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
