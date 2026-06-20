# Ders 2.7.8 — Retry addon — otomatik yeniden deneme

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.7.7

---

## 1. Bu Nedir?

Fiber client retry addon geçici hatalarda (5xx, network blip) otomatik yeniden deneme yapar; backoff ve max attempt yapılandırılabilir.
Günlük hayat analojisi:

> Kurye şirketi gibidir: isteği paketler, adresi (URL) okur, zaman aşımında geri döner. `HostClient` tek adrese, `LBClient` birden fazla sunucuya yük dağıtır — tıpkı şubeler arası kurye ağı gibi.


---

## 2. Neden Lazım?

Dağıtık sistemlerde transient failure normaldir.
Retry idempotent isteklerde availability artırır; POST'ta dikkat gerekir.

---

## 3. Nasıl Yapılır?

```go
import "github.com/gofiber/fiber/v3/client/retry"

cc := client.New().
    SetBaseURL("https://flaky.api").
    Use(retry.New(retry.Config{
        Max:     3,
        Backoff: retry.BackoffLinear(200 * time.Millisecond),
    }))

resp, err := cc.Get("/maybe-500")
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
mkdir alistirmalar/ders-2-7-8 -Force
cd alistirmalar/ders-2-7-8
go mod init ders-2-7-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **otomatik yeniden deneme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Non-idempotent POST'a blind retry | Yalnızca GET/PUT idempotent veya idempotency key ile |
| Sonsuz retry | Max attempt ve toplam timeout sınırı koy |

---

## 6. Mini Quiz

**S1:** Retry ne zaman güvenli?

**S2:** Backoff neden?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Idempotent isteklerde
**C2:** Thundering herd önleme

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Retry + circuit breaker kombinasyonu için tasarım notu yaz.

---

## Sonraki Ders

→ [Ders 2.7.9 — DialDualStack](07-09-dialdualstack-ipv6-destegi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
