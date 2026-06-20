# Ders 2.2.5 — Hook + go app.Listen() — doğru kullanım (blocking tuzağı)

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.2.4

---

## 1. Bu Nedir?

`app.Listen()` blocking çalışır; doğrudan `go app.Listen()` yapmak yaşam döngüsü yönetiminde yarış koşulu üretebilir.
Hook'larla birlikte doğru kapanış ve hata yönetimi tasarlanmalıdır.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Yanlış goroutine kullanımı; testlerin erken bitmesi, shutdown'ın çalışmaması veya sessiz hata yutulması gibi sorunlar çıkarır.

---

## 3. Nasıl Yapılır?

```go
errCh := make(chan error, 1)

go func() {
    errCh <- app.Listen(":3000")
}()

select {
case err := <-errCh:
    if err != nil { log.Printf("listen hatasi: %v", err) }
case <-time.After(2 * time.Second):
    log.Println("sunucu ayakta")
}
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).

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
mkdir alistirmalar/ders-2-2-5 -Force
cd alistirmalar/ders-2-2-5
go mod init ders-2-2-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **doğru kullanım (blocking tuzağı)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Listen hatasını goroutine içinde kaybetmek | Hata kanalına aktar |
| Ana goroutine'i bekletmemek | Signal/context ile yaşam döngüsü yönet |

---

## 6. Mini Quiz

**S1:** `go app.Listen()` neden tehlikeli olabilir?

**S2:** Doğru modelde hangi yapı önerilir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Blocking akış ve hata yönetimi bozulabilir
**C2:** Hata kanalı + signal tabanlı shutdown

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Graceful shutdown destekli minimal sunucu yaz; `Ctrl+C` sırasında hook sırasını logla.

---

## Sonraki Ders

→ [Ders 2.2.6 — ListenData AddInfo](02-06-startup-message-ozellestirme-listendata-addinfo.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
