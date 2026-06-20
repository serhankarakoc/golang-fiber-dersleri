# Ders 4.2.12 — Content negotiation ve Accept header

🟡 **Seviye:** Orta  
**Süre:** 20 dk  
**Ön koşul:** 4.2.11

---

## 1. Bu Nedir?

**Content negotiation**, istemcinin tercih ettiği yanıt formatını `Accept` header ile belirtmesidir.

```
Accept: application/json
Accept: application/xml
Accept: application/vnd.taskflow.v1+json
```

TaskFlow varsayılan: JSON; XML desteği opsiyonel.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Aynı endpoint farklı format dönebilir (JSON/XML). Accept ile istemci kontrol eder. API versiyonlama header tabanlı yapılıyorsa Accept kullanılır.

---

## 3. Nasıl Yapılır?

```go
func (h *TaskHandler) GetByID(c fiber.Ctx) error {
    task, err := h.svc.GetByID(c.Context(), id)
    if err != nil {
        return err
    }
    accept := c.Get("Accept")
    if strings.Contains(accept, "application/xml") {
        c.Set("Content-Type", "application/xml")
        return xml.NewEncoder(c).Encode(task)
    }
    return c.JSON(task)
}

// Veya middleware
app.Use(func(c fiber.Ctx) error {
    if c.Get("Accept") == "" {
        c.Set("Accept", "application/json")
    }
    return c.Next()
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-12 -Force
cd alistirmalar/ders-4-2-12
go mod init ders-4-2-12
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Content negotiation ve Accept header** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Accept kontrolü olmadan XML varsaymak | Default JSON |
| 406 dönmeyi unutmak | Desteklenmeyen format reddedilsin |
| Charset belirtmemek | application/json; charset=utf-8 |
| Her endpoint'te negotiation | Merkezi middleware veya helper |

---

## 6. Mini Quiz

**S1:** Accept header ne belirtir?

**S2:** 406 ne zaman?

**S3:** TaskFlow neden sadece JSON?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İstemcinin tercih ettiği yanıt formatı
**C2:** İstenen format sunulamıyorsa
**C3:** Basitlik; mobil/SPA yeterli

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Accept middleware yaz: sadece application/json kabul et; diğerlerine 406 döndür.

---

## Sonraki Ders

→ [Ders 4.2.13 — HATEOAS](02-13-hateoas-temelleri-opsiyonel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
