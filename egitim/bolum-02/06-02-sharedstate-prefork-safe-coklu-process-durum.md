# Ders 2.6.2 — SharedState — prefork-safe, çoklu process durum

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.6.1

---

## 1. Bu Nedir?

`SharedState`, `SharedStorage` backend üzerinden prefork-safe paylaşımlı durum sağlar. Worker process'ler aynı key space'i görür.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Prefork açıkken her child ayrı bellek alanına sahiptir; normal State senkronize olmaz.
Rate limit counter, distributed lock benzeri ihtiyaçlar SharedState ister.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{
    Prefork:       true,
    SharedStorage: memory.New(), // ornek — prod'da redis vb.
})

app.Get("/counter", func(c fiber.Ctx) error {
    ss := app.SharedState()
    n, _ := ss.Get("hits")
    hits, _ := n.(int)
    hits++
    _ = ss.Set("hits", hits)
    return c.JSON(fiber.Map{"hits": hits})
})
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.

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
mkdir alistirmalar/ders-2-6-2 -Force
cd alistirmalar/ders-2-6-2
go mod init ders-2-6-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **prefork-safe, çoklu process durum** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| SharedStorage seçmeden SharedState kullanmak | Config.SharedStorage zorunlu |
| Race condition — read-modify-write | Storage atomic operasyon veya lock |

---

## 6. Mini Quiz

**S1:** SharedState ne çözer?

**S2:** Hangi config gerekir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Çoklu process arası paylaşımlı durum
**C2:** SharedStorage (+ opsiyonel SharedStatePrefix)

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Redis SharedStorage ile cross-worker counter kur.

---

## Sonraki Ders

→ [Ders 2.6.3 — Codec helpers](06-03-setjson-getjson-setmsgpack-setcbor-setxml.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
