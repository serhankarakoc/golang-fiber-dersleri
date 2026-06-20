# Ders 4.6.4 — Güvenli dosya adı (path traversal koruması)

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.6.3

---

## 1. Bu Nedir?

**Path traversal:** Saldırgan `../../../etc/passwd` gibi dosya adı ile sistem dosyasına yazmaya çalışır.

Güvenli ad: UUID + orijinal uzantı veya sanitize edilmiş basename.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Kullanıcı controlled filename doğrudan path'e konursa arbitrary write açığı oluşur.

---

## 3. Nasıl Yapılır?

```go
import (
    "path/filepath"
    "github.com/google/uuid"
)

func safeFilename(original string) string {
    ext := filepath.Ext(original)
    ext = strings.ToLower(ext)
    allowedExt := map[string]struct{}{".pdf": {}, ".png": {}, ".jpg": {}, ".jpeg": {}}
    if _, ok := allowedExt[ext]; !ok {
        ext = ".bin"
    }
    return uuid.New().String() + ext
}

func (s *AttachmentService) Save(ctx context.Context, taskID int64, original string, r io.Reader) (string, error) {
    // Path traversal önleme
    clean := filepath.Base(original) // ../../../x → x
    if strings.Contains(clean, "..") {
        return "", errors.New("geçersiz dosya adı")
    }
    name := safeFilename(clean)
    dest := filepath.Join(s.uploadDir, fmt.Sprintf("task-%d", taskID), name)

    // dest uploadDir içinde mi?
    absDest, _ := filepath.Abs(dest)
    absRoot, _ := filepath.Abs(s.uploadDir)
    if !strings.HasPrefix(absDest, absRoot+string(os.PathSeparator)) {
        return "", errors.New("path traversal engellendi")
    }
    // os.MkdirAll + io.Copy
    return dest, nil
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-4-6-4 -Force
cd alistirmalar/ders-4-6-4
go mod init ders-4-6-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Güvenli dosya adı (path traversal koruması)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Kullanıcı filename'i path olarak kullanmak | UUID + whitelist ext |
| filepath.Join yeter sanmak | Abs + prefix kontrol |
| uploadDir relative belirsiz | Absolute path config |
| Orijinal adı DB'de saklamamak | display_name ayrı kolon |

---

## 6. Mini Quiz

**S1:** Path traversal nedir?

**S2:** filepath.Base ne?

**S3:** UUID filename faydası?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Dizin dışına çıkmak için .. kullanımı
**C2:** Son path segmentini alır
**C3:** Tahmin edilemez; çakışma yok

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Attachment tablosu: stored_name (uuid), original_name, mime, size. Download original_name ile Content-Disposition.

---

## Sonraki Ders

→ [Ders 4.6.5 — S3/MinIO](06-05-s3-minio-ile-dosya-depolama.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
