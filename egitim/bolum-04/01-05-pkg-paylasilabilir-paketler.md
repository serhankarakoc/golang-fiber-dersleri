# Ders 4.1.5 — pkg/ — paylaşılabilir paketler

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.1.4

---

## 1. Bu Nedir?

`pkg/` klasörü **başka projelerin import edebileceği** stabil Go paketlerini barındırır.

TaskFlow örneği: `pkg/response` (API zarfı), `pkg/pagination` (sayfalama meta).

**Kural:** pkg altındaki her export bir kütüphane sözleşmesidir.

---

## 2. Neden Lazım?

Gerçekten tekrar kullanılan, HTTP'den bağımsız yardımcılar pkg'de olmalı — TaskFlow CLI aracı da aynı pagination struct'ını kullanabilir. Handler'a özel kod pkg'e taşınmamalı.

---

## 3. Nasıl Yapılır?

```go
// pkg/response/envelope.go
package response

type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
    Error   *ErrorBody  `json:"error,omitempty"`
}

func OK(data interface{}) Envelope {
    return Envelope{Success: true, Data: data}
}
```

Handler kullanımı:
```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    task, err := h.svc.GetByID(c.Context(), id)
    if err != nil {
        return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")
    }
    return c.JSON(response.OK(task))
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
mkdir alistirmalar/ders-4-1-5 -Force
cd alistirmalar/ders-4-1-5
go mod init ders-4-1-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **paylaşılabilir paketler** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| İş kuralını pkg'e koymak | Service katmanında kalmalı |
| pkg'de Fiber bağımlılığı | Mümkünse stdlib; HTTP tipi handler'da |
| Her helper için pkg açmak | Gerçekten paylaşılacaksa kullan |
| Breaking change'i semver'siz yapmak | Dışarı açık API'de uyumluluk koru |

---

## 6. Mini Quiz

**S1:** pkg/ ne zaman kullanılır?

**S2:** response.Envelope neden handler dışında?

**S3:** pkg'de Fiber import etmek neden kötü?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Başka modüllerin import etmesi gereken stabil kod için
**C2:** CLI ve worker da aynı formatı kullanabilir
**C3:** Bağımlılığı gereksiz yere yayar

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

`pkg/httperr` oluştur: HTTP status + business code eşlemesi. ErrorHandler bu paketi kullansın.

---

## Sonraki Ders

→ [Ders 4.1.6 — Konfigürasyon](01-06-konfigurasyon-env-env-config-struct-validation.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
