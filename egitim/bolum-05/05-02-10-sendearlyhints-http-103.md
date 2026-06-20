# Ders 5.2.10 — SendEarlyHints (HTTP 103)

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Ders 5.2.9; 2.4.16

---

## 1. Bu Nedir?

**HTTP 103 Early Hints**, ana yanıt gelmeden tarayıcıya preload ipuçları gönderir. Fiber v3 `c.SendEarlyHints([]string{...})` ile Link header satırları erken iletir.

HTTP/2 ve destekleyen reverse proxy gerektirir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kritik CSS/JS/font erken keşfi LCP (Largest Contentful Paint) iyileştirebilir. Ağır backend işlemi sırasında tarayıcı boşta beklemek yerine asset indirebilir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/dashboard", func(c fiber.Ctx) error {
    if err := c.SendEarlyHints([]string{
        "</static/app.css>; rel=preload; as=style",
        "</static/app.js>; rel=preload; as=script",
        "</static/logo.woff2>; rel=preload; as=font; crossorigin",
    }); err != nil {
        return err
    }

    // Simüle ağır iş
    time.Sleep(400 * time.Millisecond)
    return c.Type("html").SendString(`<!DOCTYPE html><html>...</html>`)
})
```

### Destek kontrolü

- HTTP/2 terminasyon nginx'te
- Destek yoksa Fiber graceful fallback — ana yanıt normal döner

| İpucu | Açıklama |
|-------|----------|
| Sadece HTML route | API JSON'da gereksiz |
| Kritik asset seç | Her dosyayı preload etme |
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
mkdir alistirmalar/ders-5-2-10 -Force
cd alistirmalar/ders-5-2-10
go mod init ders-5-2-10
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
| Her route'ta hints | Sadece ağır HTML sayfaları |
| Preload listesi şişkin | LCP-critical subset |
| HTTP/2 desteği kontrol edilmedi | Proxy config doğrula |
| SendEarlyHints hatası yutuluyor | error return et |

---

## 6. Mini Quiz

**S1:** 103 status ne sağlar?

**S2:** SendEarlyHints parametresi?

**S3:** Ne zaman kullanma?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Erken Link/preload ipuçları
**C2:** Link header satırları slice'ı
**C3:** Hafif JSON API endpoint'lerinde

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Static asset'li HTML + Early Hints; Lighthouse LCP önce/sonra notları.

---

## Sonraki Ders

→ [Ders 5.3.1 — Yapılandırılmış loglama — `slog` + Fiber logger](05-03-01-yapilandirilmis-loglama-slog-fiber-logger.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
