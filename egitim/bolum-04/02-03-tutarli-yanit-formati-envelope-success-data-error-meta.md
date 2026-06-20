# Ders 4.2.3 — Tutarlı yanıt formatı (envelope): { success, data, error, meta }

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.2.2

---

## 1. Bu Nedir?

**Envelope (zarf)** pattern, tüm API yanıtlarını aynı JSON yapısına sarar:

```json
{
  "success": true,
  "data": { "id": 1, "title": "Fiber öğren" },
  "error": null,
  "meta": { "page": 1, "total": 100 }
}
```

Hata durumunda:
```json
{
  "success": false,
  "data": null,
  "error": { "code": "VALIDATION", "message": "başlık boş" }
}
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Bazı endpoint ham dizi, bazısı `{items:[]}` dönerse frontend karmaşıklaşır. Tek format parsing, hata gösterimi ve loglama kolaylaştırır.

---

## 3. Nasıl Yapılır?

```go
// pkg/response/envelope.go
type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
    Error   *ErrorBody  `json:"error,omitempty"`
    Meta    interface{} `json:"meta,omitempty"`
}

// internal/handler/task_handler.go
func (h *TaskHandler) List(c fiber.Ctx) error {
    page := c.QueryInt("page", 1)
    limit := c.QueryInt("limit", 20)
    tasks, total, err := h.svc.List(c.Context(), page, limit)
    if err != nil {
        return err
    }
    return c.JSON(response.Envelope{
        Success: true,
        Data:    tasks,
        Meta:    pagination.NewMeta(page, limit, total),
    })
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
mkdir alistirmalar/ders-4-2-3 -Force
cd alistirmalar/ders-4-2-3
go mod init ders-4-2-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Tutarlı yanıt formatı (envelope): { success, data, error, meta }** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Bazı endpoint'lerde ham JSON | Tüm public API envelope kullanmalı |
| error alanında stack trace | Production'da iç detay sızdırma |
| meta'yı her yanıtta zorunlu kılmak | Sadece listelerde sayfalama meta |
| success:false ama HTTP 200 | HTTP status ile envelope tutarlı olsun |

---

## 6. Mini Quiz

**S1:** Envelope'un faydası?

**S2:** meta ne zaman kullanılır?

**S3:** error.code neden gerekli?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tutarlı parsing ve hata işleme
**C2:** Sayfalama, rate limit gibi ek bilgi
**C3:** İstemci programatik hata ayrımı yapar

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

ErrorHandler envelope formatında hata dönsün; `VALIDATION`, `NOT_FOUND`, `INTERNAL` kodları tanımla.

---

## Sonraki Ders

→ [Ders 4.2.4 — API versiyonlama](02-04-api-versiyonlama-v1-v2-veya-header.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
