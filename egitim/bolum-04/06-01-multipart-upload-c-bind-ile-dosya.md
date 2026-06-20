# Ders 4.6.1 — Multipart upload — c.Bind() ile dosya

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.5.8

---

## 1. Bu Nedir?

**Multipart form**, dosya + metadata birlikte gönderilir. Fiber v3 `c.Bind().Form()` veya `c.FormFile()` ile dosya alınır.

TaskFlow: task'a ek dosya (attachment) yükleme.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

JSON ile binary dosya verimsiz (base64 şişer). Multipart standart upload yöntemidir.

---

## 3. Nasıl Yapılır?

```go
type UploadAttachmentRequest struct {
    TaskID int64               `form:"task_id"`
    File   *multipart.FileHeader `form:"file"`
}

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    file, err := c.FormFile("file")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "dosya gerekli")
    }
    taskID, err := c.FormInt("task_id")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "task_id gerekli")
    }

    f, err := file.Open()
    if err != nil {
        return err
    }
    defer f.Close()

    path, err := h.svc.Save(c.Context(), taskID, file.Filename, f, file.Size)
    if err != nil {
        return err
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(fiber.Map{
        "path": path, "filename": file.Filename, "size": file.Size,
    }))
}
```

curl:
```bash
curl -X POST http://localhost:3000/v1/attachments   -H "Authorization: Bearer $TOKEN"   -F "task_id=1"   -F "file=@./rapor.pdf"
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-6-1 -Force
cd alistirmalar/ders-4-6-1
go mod init ders-4-6-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **c.Bind() ile dosya** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Dosyayı belleğe tamamen okumak | Stream kullan; io.Copy |
| Form field adı tutarsız | API dokümantasyonunda belirt |
| Open() defer Close unutmak | defer f.Close() |
| Auth middleware unutmak | Upload korumalı route |

---

## 6. Mini Quiz

**S1:** multipart/form-data ne?

**S2:** FormFile vs Bind?

**S3:** FileHeader.Size?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Binary + field birlikte taşıyan encoding
**C2:** FormFile doğrudan; Bind struct mapping
**C3:** Client bildirimi; güven için limit kontrol

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Attachment upload endpoint: metadata DB'ye, dosya geçici diske. List attachments by task_id.

---

## Sonraki Ders

→ [Ders 4.6.2 — Dosya boyutu limiti](06-02-dosya-boyutu-limiti.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
