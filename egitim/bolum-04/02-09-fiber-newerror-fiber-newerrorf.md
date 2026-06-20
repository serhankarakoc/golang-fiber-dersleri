# Ders 4.2.9 — fiber.NewError, fiber.NewErrorf

🟡 **Seviye:** Orta  
**Süre:** 20 dk  
**Ön koşul:** 4.2.8

---

## 1. Bu Nedir?

`fiber.NewError(code, message)` ve `fiber.NewErrorf(code, format, args...)` HTTP status taşıyan hata oluşturur.

ErrorHandler `*fiber.Error` tipini tanır ve doğru status ile yanıt verir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

`errors.New("not found")` status bilgisi taşımaz; ErrorHandler 500 döner. fiber.NewError ile 404/403/422 açıkça belirtilir.

---

## 3. Nasıl Yapılır?

```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    id, err := c.ParamsInt("id")
    if err != nil || id <= 0 {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz id")
    }
    task, err := h.svc.GetByID(c.Context(), int64(id))
    if errors.Is(err, repository.ErrNotFound) {
        return fiber.NewErrorf(fiber.StatusNotFound, "görev %d bulunamadı", id)
    }
    if err != nil {
        return err // 500
    }
    return c.JSON(response.OK(task))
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
mkdir alistirmalar/ders-4-2-9 -Force
cd alistirmalar/ders-4-2-9
go mod init ders-4-2-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **fiber.NewError, fiber.NewErrorf** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| fmt.Errorf ile 404 dönmeye çalışmak | fiber.NewError kullan |
| Sensitive bilgiyi error mesajına yazmak | Generic mesaj; detay logda |
| Her yerde magic number | const veya helper: ErrNotFound() |
| Error'u swallow etmek | return etmeyi unutma |

---

## 6. Mini Quiz

**S1:** NewError vs errors.New?

**S2:** NewErrorf ne zaman?

**S3:** ErrorHandler fiber.Error'ı nasıl ayırır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** NewError HTTP code taşır
**C2:** Formatlı mesaj gerektiğinde
**C3:** errors.As ile

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

internal/apperr paketi oluştur: NotFound(msg), BadRequest(msg) helper'ları fiber.NewError dönsün.

---

## Sonraki Ders

→ [Ders 4.2.10 — Validation 422](02-10-validation-hatalari-422-unprocessable-entity.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
