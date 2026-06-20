# Ders 4.6.2 — Dosya boyutu limiti

🟡 **Seviye:** Orta  
**Süre:** 20 dk  
**Ön koşul:** 4.6.1

---

## 1. Bu Nedir?

Upload boyutu sınırlandırılmazsa disk/bellek tükenir. Fiber `BodyLimit` ve handler seviyesi kontrol.

TaskFlow: max 10 MB attachment.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

DoS: devasa dosya upload. Limit hem Fiber config hem handler'da enforce edilmeli.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{
    BodyLimit: 10 * 1024 * 1024, // 10 MB global
})

const maxAttachmentSize = 10 * 1024 * 1024

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, err := c.FormFile("file")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    if file.Size > maxAttachmentSize {
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya 10MB'dan büyük")
    }
    // stream okurken de limit:
    lr := io.LimitReader(src, maxAttachmentSize+1)
    n, err := io.Copy(dst, lr)
    if n > maxAttachmentSize {
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "dosya çok büyük")
    }
    // ...
}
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
mkdir alistirmalar/ders-4-6-2 -Force
cd alistirmalar/ders-4-6-2
go mod init ders-4-6-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Dosya boyutu limiti** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sadece Content-Length güvenmek | Stream okurken LimitReader |
| Limit çok yüksek | İş gereksinimine göre |
| 413 mesajı belirsiz | Max boyutu mesajda söyle |
| Global limit upload için düşük | Route bazlı farklı limit zor |

---

## 6. Mini Quiz

**S1:** 413 status?

**S2:** BodyLimit ne?

**S3:** LimitReader neden?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Request Entity Too Large
**C2:** Fiber global request body sınırı
**C3:** Stream sırasında boyut aşımını yakala

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Config'ten MAX_UPLOAD_MB oku; limit middleware veya handler'da uygula.

---

## Sonraki Ders

→ [Ders 4.6.3 — MIME doğrulama](06-03-mime-type-dogrulama.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
