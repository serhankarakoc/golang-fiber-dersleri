# Ders 8.12 — Dosya Eki Yükleme (S3/MinIO)

🏆 **Seviye:** Uzman  
**Süre:** ~65 dakika  
**Ön koşul:** Ders 8.11

---

## 1. Bu Nedir?

**Attachment (dosya eki)**, task'a bağlı dosyaları S3 uyumlu depoda (MinIO lokal) saklar. Akış:

```
İstemci → POST multipart/form-data → API
       → MinIO'ya yükle (file_key)
       → attachments tablosuna metadata kaydet
       → GET ile presigned URL veya proxy download
```

MinIO, AWS S3 API'si ile uyumlu açık kaynak object storage'dır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Veritabanında binary saklamak kötü pratik (boyut, performans)
- S3 standardı production'da yaygın
- Presigned URL ile doğrudan indirme (API yükünü azaltır)
- MIME type ve boyut kontrolü güvenlik için şart

---

## 3. Nasıl Yapılır?

### MinIO başlat

```powershell
docker run -d --name taskflow-minio `
  -p 9000:9000 -p 9001:9001 `
  -e MINIO_ROOT_USER=minioadmin `
  -e MINIO_ROOT_PASSWORD=minioadmin `
  minio/minio server /data --console-address ":9001"
```

### Storage client

```go
// internal/storage/s3.go
import "github.com/minio/minio-go/v7"

type S3Storage struct {
    client *minio.Client
    bucket string
}

func NewS3Storage(cfg config.StorageConfig) (*S3Storage, error) {
    client, err := minio.New(cfg.Endpoint, &minio.Options{
        Creds:  credentials.NewStaticV4(cfg.AccessKey, cfg.SecretKey, ""),
        Secure: cfg.UseSSL,
    })
    if err != nil {
        return nil, err
    }
    return &S3Storage{client: client, bucket: cfg.Bucket}, nil
}

func (s *S3Storage) Upload(ctx context.Context, key string, reader io.Reader, size int64, contentType string) error {
    _, err := s.client.PutObject(ctx, s.bucket, key, reader, size, minio.PutObjectOptions{
        ContentType: contentType,
    })
    return err
}

func (s *S3Storage) PresignedGetURL(ctx context.Context, key string, expiry time.Duration) (string, error) {
    u, err := s.client.PresignedGetObject(ctx, s.bucket, key, expiry, nil)
    if err != nil {
        return "", err
    }
    return u.String(), nil
}
```

### Upload handler

```go
const maxFileSize = 10 << 20 // 10 MB

func (h *AttachmentHandler) Upload(c fiber.Ctx) error {
    taskID, _ := uuid.Parse(c.Params("taskID"))
    userID, _ := uuid.Parse(c.Locals("userID").(string))

    file, err := c.FormFile("file")
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "file alanı zorunlu")
    }
    if file.Size > maxFileSize {
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "max 10MB")
    }

    allowed := map[string]bool{
        "image/png": true, "image/jpeg": true,
        "application/pdf": true, "text/plain": true,
    }
    contentType := file.Header.Get("Content-Type")
    if !allowed[contentType] {
        return fiber.NewError(fiber.StatusBadRequest, "desteklenmeyen dosya tipi")
    }

    key := fmt.Sprintf("tasks/%s/%s-%s", taskID, uuid.New().String(), file.Filename)
    f, _ := file.Open()
    defer f.Close()

    if err := h.storage.Upload(c.Context(), key, f, file.Size, contentType); err != nil {
        return err
    }

    att, err := h.svc.Save(c.Context(), domain.Attachment{
        TaskID:     taskID,
        UploadedBy: userID,
        FileName:   file.Filename,
        FileKey:    key,
        FileSize:   file.Size,
        MimeType:   contentType,
    })
    return c.Status(fiber.StatusCreated).JSON(att)
}
```

### Download

```go
func (h *AttachmentHandler) DownloadURL(c fiber.Ctx) error {
    attID, _ := uuid.Parse(c.Params("attachmentID"))
    att, err := h.svc.FindByID(c.Context(), attID)
    if err != nil {
        return err
    }
    url, err := h.storage.PresignedGetURL(c.Context(), att.FileKey, 15*time.Minute)
    if err != nil {
        return err
    }
    return c.JSON(fiber.Map{"url": url, "expires_in": 900})
}
```

### Fiber v3 multipart

```go
// fiber v3 FormFile kullanımı
file, err := c.FormFile("file")
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-8-12 -Force
cd alistirmalar/ders-8-12
go mod init ders-8-12
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Dosya Eki Yükleme (S3/MinIO)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Dosyayı DB'ye BYTEA olarak koymak | Object storage + metadata tablo |
| MIME'ı sadece extension'dan almak | Content-Type header + magic byte |
| Public bucket | Private bucket + presigned URL |
| Orijinal dosya adını key olarak kullanmak | UUID prefix ekle |
| Upload hatasında DB kaydı | Önce storage, başarılıysa DB (veya compensating delete) |

---

## 6. Mini Quiz

**S1:** Presigned URL ne işe yarar?

**S2:** Max dosya boyutu neden sınırlanır?

**S3:** `file_key` formatı neden UUID içerir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Süreli, imzalı indirme linki; API proxy gerekmez.

**C2:** DoS ve depolama maliyeti kontrolü.

**C3:** Dosya adı çakışmasını ve tahmin edilebilirliği önler.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

MinIO upload + metadata + presigned download. MIME ve boyut validasyonu.

Commit: `feat: S3/MinIO file attachments (ders 8.12)`

---

## Sonraki Ders

→ [Ders 8.13 — Bildirim sistemi (SSE)](08-13-bildirim-sistemi-sse.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
