# Ders 2.6.3 — SetJSON, GetJSON, SetMsgPack, SetCBOR, SetXML

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.6.2

---

## 1. Bu Nedir?

SharedState codec-aware helper'lar: `SetJSON`/`GetJSON`, `SetMsgPack`, `SetCBOR`, `SetXML` struct'ları serialize ederek saklar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Ham `Set(any)` yerine typed codec tutarlı encoding ve versiyonlama sağlar.
Büyük struct'ları verimli binary formatla saklayabilirsin.

---

## 3. Nasıl Yapılır?

```go
type Config struct {
    Theme string `json:"theme"`
    Lang  string `json:"lang"`
}

app.Get("/config", func(c fiber.Ctx) error {
    ss := app.SharedState()
    var cfg Config
    if err := ss.GetJSON("site_config", &cfg); err != nil {
        cfg = Config{Theme: "light", Lang: "tr"}
        _ = ss.SetJSON("site_config", cfg)
    }
    return c.JSON(cfg)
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
mkdir alistirmalar/ders-2-6-3 -Force
cd alistirmalar/ders-2-6-3
go mod init ders-2-6-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SetJSON, GetJSON, SetMsgPack, SetCBOR, SetXML** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| GetJSON tip uyuşmazlığı | Struct tipini sabit tut, migration planla |
| Boş key kullanmak | SharedState boş key'de no-op |

---

## 6. Mini Quiz

**S1:** JSON saklama?

**S2:** Binary alternatif?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `SetJSON` / `GetJSON`
**C2:** MsgPack veya CBOR helper'ları

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Site config'i SharedState JSON'da tut; PUT ile güncelle.

---

## Sonraki Ders

→ [Ders 2.6.4 — SharedStorage](06-04-sharedstorage-ve-sharedstateprefix.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
