# Ders 2.3.2 — All — tüm metodlara yanıt

🟢 **Seviye:** Başlangıç  
**Süre:** 20 dk  
**Ön koşul:** 2.3.1

---

## 1. Bu Nedir?

`app.All`, aynı path'e gelen tüm metodları tek handler'da yakalar.
Bakım endpoint'i veya fallback davranışlarda pratiktir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her metodu tek tek yazmak gereksiz olduğu bazı durumlarda kodu sadeleştirir.

---

## 3. Nasıl Yapılır?

```go
app.All("/debug/echo", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "method": c.Method(),
        "path":   c.Path(),
    })
})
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
mkdir alistirmalar/ders-2-3-2 -Force
cd alistirmalar/ders-2-3-2
go mod init ders-2-3-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tüm metodlara yanıt** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| İş kurallarını `All` içinde şişirmek | Sadece gerçekten ortak davranışlarda kullan |
| Güvenlik kontrollerini metod bazlı yapmamak | Gerekirse içeride metod switch uygula |

---

## 6. Mini Quiz

**S1:** `All` ne zaman mantıklı?

**S2:** Ne zaman sakıncalı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Metoddan bağımsız ortak cevaplarda
**C2:** Metod semantiği farklı iş akışlarında

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`/maintenance` için `All` endpoint'i yaz, sadece belirli IP'lere izin ver.

---

## Sonraki Ders

→ [Ders 2.3.3 — Group](03-03-route-gruplari-group-ve-prefix.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
