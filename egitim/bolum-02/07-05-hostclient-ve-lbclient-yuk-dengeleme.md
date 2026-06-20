# Ders 2.7.5 — HostClient ve LBClient — yük dengeleme

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.7.4

---

## 1. Bu Nedir?

`HostClient` tek host'a optimize client; `LBClient` birden fazla upstream arasında yük dağıtır (round-robin vb.).
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Microservice replica'larına manuel URL rotasyonu hataya açıktır.
LBClient health ve dağıtım mantığını merkezileştirir.

---

## 3. Nasıl Yapılır?

```go
hc := client.NewHostClient("https://api-1.internal")

lb := client.NewLBClient([]string{
    "https://api-1.internal",
    "https://api-2.internal",
    "https://api-3.internal",
})

resp, err := lb.Get("/health")
defer resp.Close()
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
mkdir alistirmalar/ders-2-7-5 -Force
cd alistirmalar/ders-2-7-5
go mod init ders-2-7-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **yük dengeleme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| LB without health check | Ölü node'a sürekli istek — health stratejisi ekle |
| HostClient'ı farklı host URL ile karıştırmak | Host sabit, path değişir |

---

## 6. Mini Quiz

**S1:** LBClient ne yapar?

**S2:** HostClient ne zaman?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Çoklu upstream arasında istek dağıtır
**C2:** Tek host yüksek performans client

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

3 replica mock server + LBClient ile basit yük dengeleme demo'su.

---

## Sonraki Ders

→ [Ders 2.7.6 — fasthttp client](07-06-mevcut-fasthttp-client-tan-olusturma.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
