# Ders 2.7.6 — Mevcut fasthttp client'tan oluşturma

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.7.5

---

## 1. Bu Nedir?

Mevcut `*fasthttp.Client` veya HostClient'ı Fiber v3 client'a `NewWithHostClient` / benzeri adapter ile sarmalayarak hook, retry ve config tutarlılığı sağlarsın.
Günlük hayat analojisi:

> Kurye şirketi gibidir: isteği paketler, adresi (URL) okur, zaman aşımında geri döner. `HostClient` tek adrese, `LBClient` birden fazla sunucuya yük dağıtır — tıpkı şubeler arası kurye ağı gibi.


---

## 2. Neden Lazım?

Legacy fasthttp tuning (TLS, max conns) boşa gitmesin.
Kademeli migration'da mevcut client altyapısını korursun.

---

## 3. Nasıl Yapılır?

```go
import "github.com/valyala/fasthttp"

raw := &fasthttp.Client{
    MaxConnsPerHost: 512,
    ReadTimeout:     5 * time.Second,
}

cc := client.NewWithHostClient(raw, "https://legacy.internal")

resp, err := cc.Get("/status")
defer resp.Close()
```
### Üretim ipuçları

- Her istekte yeni client oluşturma; `AcquireClient` / pool kullan.
- Outbound timeout her zaman tanımla; sonsuz bekleyen goroutine leak yapar.
- Retry sadece idempotent isteklerde (GET); POST'ta dikkatli ol.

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
mkdir alistirmalar/ders-2-7-6 -Force
cd alistirmalar/ders-2-7-6
go mod init ders-2-7-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Mevcut fasthttp client'tan oluşturma** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| İki ayrı client pool'u paralel kullanmak | Mümkünse tek sarmalanmış client |
| fasthttp timeout ile Fiber timeout çakışması | Tek katmanda net timeout belirle |

---

## 6. Mini Quiz

**S1:** Neden wrap?

**S2:** NewWithHostClient ne alır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Mevcut fasthttp ayarlarını korumak
**C2:** fasthttp client + base host

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Legacy fasthttp client'ı Fiber v3'e taşı; connection limit ayarlarını belgele.

---

## Sonraki Ders

→ [Ders 2.7.7 — Iterator metodları](07-07-iterator-metodlari-go-1-23-range.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
