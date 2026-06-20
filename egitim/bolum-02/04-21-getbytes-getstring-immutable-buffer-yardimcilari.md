# Ders 2.4.21 — GetBytes / GetString — immutable buffer yardımcıları

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.4.20

---

## 1. Bu Nedir?

v3'te `GetBytes` ve `GetString` **App seviyesinde** yardımcıdır: `c.App().GetString()` / `c.App().GetBytes()`. `Immutable: true` iken request/response buffer referansı varsa güvenli kopya üretir; değilse zero-copy dönebilir.

v2'deki global `fiber.GetString` kaldırıldı; yerine App helper + `utils` paketi kullanılır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Handler dışına (goroutine, cache key) body/param taşırken buffer invalidation riskini yönetir.
Immutable kapalıyken bile App helper ne zaman kopyalayacağını bilir.

---

## 3. Nasıl Yapılır?

```go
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
mkdir alistirmalar/ders-2-4-21 -Force
cd alistirmalar/ders-2-4-21
go mod init ders-2-4-21
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **immutable buffer yardımcıları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| v2 `fiber.GetString` import etmek | v3'te `c.App().GetString` kullan |
| Immutable açıkken maliyeti yok saymak | Her kopyanın allocation maliyeti vardır |

---

## 6. Mini Quiz

**S1:** GetString nereden çağrılır?

**S2:** Immutable ne zaman şart?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.App().GetString(...)`
**C2:** Veriyi handler ömrü dışına taşırken

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Benchmark: raw `string(c.Body())` vs `c.App().GetBytes` — immutable açık/kapalı karşılaştır.

---

## Sonraki Ders

→ [Ders 2.4.22 — Değer gizleme (redact)](04-22-deger-gizleme-redact-hassas-veri-maskeleme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
