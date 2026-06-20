# Ders 2.1.9 — v2 → v3 kırılma değişiklikleri

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.1.8

---

## 1. Bu Nedir?

Fiber v3, bazı API yüzeylerinde v2 ile uyumsuz değişiklikler getirir.

| Konu | v2 | v3 |
|---|---|---|
| Import | `fiber/v2` | `fiber/v3` |
| Handler imzası | `func(*fiber.Ctx) error` benzeri kullanım kalıpları | `func(c fiber.Ctx) error` |
| Bazı yardımcılar | v2 davranışı | v3 düzenlemeleri |
| Ekosistem | eski middleware sürümleri | v3 uyumlu paket gereksinimi |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Kör migration, derleme hatası kadar davranış farkı da üretir.
Kırılma tablosu ile riskleri önceden görürsün.

---

## 3. Nasıl Yapılır?

```go
// v3 import
import "github.com/gofiber/fiber/v3"

app.Get("/migrate-check", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{"status": "v3-ready"})
})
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
mkdir alistirmalar/ders-2-1-9 -Force
cd alistirmalar/ders-2-1-9
go mod init ders-2-1-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **v2 → v3 kırılma değişiklikleri** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Import yolunu değiştirip middleware sürümlerini unutmamak | Bağımlılıkları v3 uyumlu güncelle |
| Sadece compile geçmesini başarı saymak | Davranış testleri de çalıştır |

---

## 6. Mini Quiz

**S1:** Migration'da ilk kontrol nedir?

**S2:** Davranış regressions nasıl azaltılır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Import ve handler imzaları
**C2:** Karşılaştırmalı test setiyle

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Kendi projene özel `v2->v3 kırılma checklist` dosyası üret (en az 10 madde).

---

## Sonraki Ders

→ [Ders 2.1.10 — fiber migrate --to v3](01-10-fiber-migrate-to-v3-cli-gecis-araci.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
