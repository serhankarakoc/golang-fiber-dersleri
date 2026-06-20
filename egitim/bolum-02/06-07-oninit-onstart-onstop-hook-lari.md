# Ders 2.6.7 — OnInit, OnStart, OnStop hook'ları

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.6.6

---

## 1. Bu Nedir?

Servis lifecycle hook'ları: `OnInit` kayıt, `OnStart` ayağa kalkış, `OnStop` graceful shutdown sırasında temizlik.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

DB pool, message consumer gibi kaynaklar shutdown'da kapatılmazsa leak olur.
Hook sırası öngörülebilir kapanış sağlar.

---

## 3. Nasıl Yapılır?

```go
type Worker struct{ stop chan struct{} }

func (w *Worker) OnStart(_ context.Context) error {
    go w.loop()
    return nil
}

func (w *Worker) OnStop(_ context.Context) error {
    close(w.stop)
    return nil
}

func (w *Worker) loop() {
    for {
        select {
        case <-w.stop:
            return
        case <-time.After(time.Second):
            // is
        }
    }
}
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
mkdir alistirmalar/ders-2-6-7 -Force
cd alistirmalar/ders-2-6-7
go mod init ders-2-6-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **OnInit, OnStart, OnStop hook'ları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| OnStop'ta blocking işlem | Timeout'lu context kullan |
| OnStart'ta hata dönüp app'i yarım bırakmak | Startup fail-fast stratejisi belirle |

---

## 6. Mini Quiz

**S1:** OnStop ne zaman?

**S2:** OnInit vs OnStart?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Graceful shutdown
**C2:** Init hazırlık, Start aktif çalışma

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Background worker servisi yaz; OnStart/OnStop ile temiz lifecycle göster.

---

## Sonraki Ders

→ [Ders 2.7.1 — HTTP Client pool](07-01-fiber-acquireclient-releaseclient.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
