# Ders 4.6.6 — SendFile ile dosya sunumu

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.6.5

---

## 1. Bu Nedir?

**SendFile**, dosyayı HTTP yanıt gövdesi olarak verimli stream eder. Fiber `c.SendFile()` veya `c.Download()` kullanır.

TaskFlow: attachment indirme endpoint'i.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Dosyayı belleğe okuyup JSON'a koymak büyük dosyada bellek patlatır. SendFile kernel seviyesinde zero-copy benzeri verimlilik sağlar.

---

## 3. Nasıl Yapılır?

```go
func (h *AttachmentHandler) Download(c fiber.Ctx) error {
    id, _ := c.ParamsInt("id")
    att, err := h.svc.GetByID(c.Context(), int64(id))
    if err != nil {
        return fiber.NewError(fiber.StatusNotFound, "ek bulunamadı")
    }
    // yetki kontrolü
    if err := h.svc.CanAccess(c.Context(), att, c.Locals("user_id").(int64)); err != nil {
        return fiber.NewError(fiber.StatusForbidden, "erişim yok")
    }

    if h.storage.IsLocal() {
        c.Set("Content-Disposition", fmt.Sprintf(`attachment; filename="%s"`, att.OriginalName))
        c.Set("Content-Type", att.MimeType)
        return c.SendFile(att.LocalPath)
    }
    // S3: redirect presigned URL
    url, err := h.storage.PresignedGet(c.Context(), att.S3Key, 15*time.Minute)
    if err != nil {
        return err
    }
    return c.Redirect().To(url)
}
```

Cache header (public static):
```go
c.Set("Cache-Control", "private, max-age=3600")
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-6-6 -Force
cd alistirmalar/ders-4-6-6
go mod init ders-4-6-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SendFile ile dosya sunumu** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Path traversal download'da | DB'deki path/key güvenilir kaynak |
| Auth bypass download | Her indirmede yetki kontrol |
| Content-Type yanlış | DB'deki mime kullan |
| Büyük dosyada belleğe okuma | SendFile/stream kullan |

---

## 6. Mini Quiz

**S1:** SendFile vs io.ReadAll?

**S2:** Content-Disposition attachment?

**S3:** S3'te neden redirect?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** SendFile stream; bellek verimli
**C2:** Tarayıcı indirme tetikler
**C3:** Backend bandwidth tasarrufu

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Download endpoint tamamla: local + S3 modu, auth, mime, filename. E2E test: upload → download → hash karşılaştır.

---

## Sonraki Ders

→ [Bölüm 5](../bolum-05/README.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
