# Ders 2.7.1 — fiber.AcquireClient() / ReleaseClient() — v3 client paketi

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.6.7

---

## 1. Bu Nedir?

Fiber v3 HTTP client **`github.com/gofiber/fiber/v3/client`** paketindedir. v2'deki `fiber.AcquireClient()` / `ReleaseClient()` yerine `client.New()` ile kalıcı client ve `client.AcquireRequest()` / `client.ReleaseRequest()` ile istek pool'u kullanılır.

| v2 | v3 |
|---|---|
| `fiber.AcquireClient()` | `client.New()` |
| `fiber.ReleaseClient(c)` | client yaşam döngüsü / `Close()` |
| — | `client.AcquireRequest()` / `ReleaseRequest()` |
Günlük hayat analojisi:

> Kurye şirketi gibidir: isteği paketler, adresi (URL) okur, zaman aşımında geri döner. `HostClient` tek adrese, `LBClient` birden fazla sunucuya yük dağıtır — tıpkı şubeler arası kurye ağı gibi.


---

## 2. Neden Lazım?

Pool tabanlı client allocation ve GC baskısını azaltır.
v3 client axios-benzeri config, hook ve retry addon sunar.

---

## 3. Nasıl Yapılır?

```go
import (
    "github.com/gofiber/fiber/v3/client"
)

func main() {
    cc := client.New().
        SetBaseURL("https://httpbin.org").
        SetTimeout(5 * time.Second)

    req := client.AcquireRequest()
    defer client.ReleaseRequest(req)

    req.SetClient(cc)
    req.SetMethod("GET")
    req.SetURL("/get")

    resp, err := req.Send()
    if err != nil {
        panic(err)
    }
    defer resp.Close()
    fmt.Println(resp.StatusCode(), resp.String())
}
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
mkdir alistirmalar/ders-2-7-1 -Force
cd alistirmalar/ders-2-7-1
go mod init ders-2-7-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **v3 client paketi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| v2 AcquireClient import etmek | v3 `client` paketine geç |
| ReleaseRequest sonrası req kullanmak | Use-after-release data race riski |

---

## 6. Mini Quiz

**S1:** v3 client nasıl oluşturulur?

**S2:** Request pool geri verme?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `client.New()`
**C2:** `client.ReleaseRequest(req)`

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

v2 AcquireClient kullanan kodu v3 client paketine migrate et; notlarını yaz.

---

## Sonraki Ders

→ [Ders 2.7.2 — GET/POST/PUT/DELETE](07-02-get-post-put-delete-istekleri.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
