# Ders 2.3.18 — net/http ve fasthttp handler desteği

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.3.17

---

## 1. Bu Nedir?

Fiber v3, hem `net/http` hem `fasthttp` handler'larını adapter ile çalıştırabilir.
Bu, mevcut kodu aşamalı taşıma stratejisinde avantaj sağlar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Tam yeniden yazım yerine kademeli migration maliyeti düşürür.
Eski servis parçalarını kontrollü biçimde yeni çekirdeğe bağlayabilirsin.

---

## 3. Nasıl Yapılır?

```go
// net/http handler
app.Get("/legacy-http", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
    w.WriteHeader(200)
    _, _ = w.Write([]byte("legacy net/http"))
}))

// fasthttp handler
app.Get("/legacy-fast", func(rc *fasthttp.RequestCtx) {
    rc.SetStatusCode(200)
    rc.SetBodyString("legacy fasthttp")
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
mkdir alistirmalar/ders-2-3-18 -Force
cd alistirmalar/ders-2-3-18
go mod init ders-2-3-18
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **net/http ve fasthttp handler desteği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Adapter kullandığını unutup native performans beklemek | Kritik path'lerde native'e geç |
| Yanıt başlıklarını adapter farkı nedeniyle gözden kaçırmak | Header testleri ekle |

---

## 6. Mini Quiz

**S1:** Adapter desteğinin temel faydası nedir?

**S2:** En yüksek kontrol hangi stilde?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Kademeli geçişi kolaylaştırması
**C2:** Native fiber handler

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Legacy net/http endpoint'lerinden birini Fiber native'e çevir ve farkları not al.

---

## Sonraki Ders

→ [Ders 2.3.19 — Express/Koa tarzı handler'lar](03-19-express-koa-tarzi-req-res-ve-next-callback-handler-lari.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
