# Ders 2.6.6 — Service bağımlılıkları (DependsOn)

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.6.5

---

## 1. Bu Nedir?

`DependsOn` servis başlatma sırasını tanımlar: örneğin `OrderService` → `PaymentService` → `DB` zinciri.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Yanlış init sırası nil pointer veya half-ready servis hatası üretir.
Açık bağımlılık grafiği startup hatalarını erken yakalar.

---

## 3. Nasıl Yapılır?

```go
// Ornek: PaymentService DB'ye bagimli
app.Services().
    Register(dbService{}).
    Register(paymentService{}, fiber.ServiceConfig{
        DependsOn: []any{(*dbService)(nil)},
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
mkdir alistirmalar/ders-2-6-6 -Force
cd alistirmalar/ders-2-6-6
go mod init ders-2-6-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Service bağımlılıkları (DependsOn)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Döngüsel DependsOn | Dependency graph'ta cycle oluşturma |
| DependsOn tipini yanlış vermek | Interface veya concrete pointer tipi tutarlı olsun |

---

## 6. Mini Quiz

**S1:** DependsOn ne belirler?

**S2:** Cycle riski?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Servis başlatma sırası
**C2:** A→B→A bağımlılığı startup'ı kırar

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

DB → Cache → API servis grafiği çiz; DependsOn ile uygula.

---

## Sonraki Ders

→ [Ders 2.6.7 — Service hook'ları](06-07-oninit-onstart-onstop-hook-lari.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
