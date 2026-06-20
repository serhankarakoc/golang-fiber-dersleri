# Ders 2.4.16 — SendEarlyHints (HTTP 103)

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.4.15

---

## 1. Bu Nedir?

HTTP 103 Early Hints, ana yanıt gelmeden tarayıcıya preload ipuçları gönderir. Fiber v3 `SendEarlyHints` ile Link header'ları erken iletir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Font, CSS, kritik JS gibi kaynakların erken keşfi LCP metriklerini iyileştirebilir.
CDN + HTTP/2 ortamında fark daha belirgin olur.

---

## 3. Nasıl Yapılır?

```go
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
mkdir alistirmalar/ders-2-4-16 -Force
cd alistirmalar/ders-2-4-16
go mod init ders-2-4-16
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SendEarlyHints (HTTP 103)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Early hints olmadan preload Link'i ana yanıtta bırakmak | Kritik kaynaklar için 103 değerlendir |
| Her istekte hints göndermek | Yalnızca HTML sayfa route'larında kullan |

---

## 6. Mini Quiz

**S1:** 103 status ne sağlar?

**S2:** SendEarlyHints parametresi?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Erken Link/preload ipuçları
**C2:** Link header satırları slice'ı

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Static asset'li basit HTML sayfasında Early Hints aç/kapa waterfall karşılaştırması yap.

---

## Sonraki Ders

→ [Ders 2.4.17 — Redirect API](04-17-redirect-yeni-redirect-api.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
