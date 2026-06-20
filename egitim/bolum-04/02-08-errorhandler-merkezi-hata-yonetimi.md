# Ders 4.2.8 — ErrorHandler — merkezi hata yönetimi

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.2.7

---

## 1. Bu Nedir?

Fiber **ErrorHandler**, handler'lardan dönen hataları tek noktada yakalar ve tutarlı JSON üretir.

Handler'da `return err` yeterli; status code ve mesaj ErrorHandler tarafından belirlenir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her handler'da `c.Status(500).JSON(...)` tekrarı bakım kabusudur. Merkezi handler loglama, envelope formatı ve production'da stack trace gizleme sağlar.

---

## 3. Nasıl Yapılır?

```go
// internal/middleware/error_handler.go
func ErrorHandler(c fiber.Ctx, err error) error {
    code := fiber.StatusInternalServerError
    msg := "sunucu hatası"
    errCode := "INTERNAL"

    var fe *fiber.Error
    if errors.As(err, &fe) {
        code = fe.Code
        msg = fe.Message
        errCode = mapStatusToCode(fe.Code)
    }

    log.Printf("request_id=%v err=%v", c.Locals("request_id"), err)

    return c.Status(code).JSON(response.Envelope{
        Success: false,
        Error:   &response.ErrorBody{Code: errCode, Message: msg},
    })
}

// cmd/api/main.go
app := fiber.New(fiber.Config{ErrorHandler: middleware.ErrorHandler})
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
mkdir alistirmalar/ders-4-2-8 -Force
cd alistirmalar/ders-4-2-8
go mod init ders-4-2-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **merkezi hata yönetimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Handler'da her hatayı manuel JSON'lamak | return fiber.NewError veya return err |
| Stack trace client'a göndermek | Sadece logla |
| ErrorHandler'da panic yutmak | panic recovery ayrı middleware |
| Log'da request_id olmaması | RequestID middleware ile eşle |

---

## 6. Mini Quiz

**S1:** ErrorHandler ne zaman çalışır?

**S2:** fiber.Error avantajı?

**S3:** Production'da 500 mesajı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Handler error döndürdüğünde
**C2:** HTTP status + mesaj taşır
**C3:** Generic; detay logda

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

ErrorHandler'a `ValidationError`, `NotFoundError` custom tip desteği ekle; errCode otomatik eşlensin.

---

## Sonraki Ders

→ [Ders 4.2.9 — fiber.NewError](02-09-fiber-newerror-fiber-newerrorf.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
