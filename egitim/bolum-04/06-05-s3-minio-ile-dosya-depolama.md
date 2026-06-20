# Ders 4.6.5 — S3/MinIO ile dosya depolama

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.6.4

---

## 1. Bu Nedir?

**S3** (AWS) ve **MinIO** (S3 uyumlu self-hosted) object storage'dır. TaskFlow production'da dosyaları disk yerine bucket'ta saklar.

```
s3://taskflow-attachments/task-42/uuid.pdf
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Local disk pod'lar arası paylaşılmaz; Kubernetes'te ephemeral. S3 ölçeklenebilir, yedekli, CDN entegrasyonu kolay.

---

## 3. Nasıl Yapılır?

docker-compose MinIO:
```yaml
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
```

Go AWS SDK v2:
```go
import "github.com/aws/aws-sdk-go-v2/service/s3"

func (s *S3Storage) Put(ctx context.Context, key string, r io.Reader, size int64, contentType string) error {
    _, err := s.client.PutObject(ctx, &s3.PutObjectInput{
        Bucket:        aws.String(s.bucket),
        Key:           aws.String(key),
        Body:          r,
        ContentLength: aws.Int64(size),
        ContentType:   aws.String(contentType),
    })
    return err
}

func (s *S3Storage) PresignedGet(ctx context.Context, key string, expiry time.Duration) (string, error) {
    ps := s3.NewPresignClient(s.client)
    req, err := ps.PresignGetObject(ctx, &s3.GetObjectInput{
        Bucket: aws.String(s.bucket),
        Key:    aws.String(key),
    }, s3.WithPresignExpires(expiry))
    return req.URL, err
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-6-5 -Force
cd alistirmalar/ders-4-6-5
go mod init ders-4-6-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **S3/MinIO ile dosya depolama** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Bucket public ACL | Private bucket + presigned URL |
| Credential hardcode | Env / IAM role |
| Aynı key overwrite | UUID key kullan |
| Local dev'de S3 zorunlu | Interface ile local/S3 swap |

---

## 6. Mini Quiz

**S1:** MinIO ne?

**S2:** Presigned URL?

**S3:** PutObject key?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** S3 uyumlu self-hosted object storage
**C2:** Geçici imzalı indirme linki
**C3:** Bucket içinde dosya yolu

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Storage interface: LocalStorage + S3Storage. Config STORAGE=local|s3 ile seç. MinIO integration test.

---

## Sonraki Ders

→ [Ders 4.6.6 — SendFile](06-06-sendfile-ile-dosya-sunumu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
