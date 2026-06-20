# Ders 2.2.2 — OnPreStartupMessage / OnPostStartupMessage — banner özelleştirme

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 2.2.1

---

## 1. Bu Nedir?

Bu hook'lar startup banner'ının öncesi ve sonrasında çalışır.
Log düzeni, ortama özel bilgi gösterimi ve açılış mesajı kontrolü için idealdir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Dağınık startup logları operasyon ekiplerinin işini zorlaştırır.
Düzenli banner akışıyla ortam bilgisi net görünür.

---

## 3. Nasıl Yapılır?

```go
h := app.Hooks()

h.OnPreStartupMessage(func() error {
    fmt.Println("[BOOT] config kontrolu")
    return nil
})

h.OnPostStartupMessage(func() error {
    fmt.Println("[BOOT] servis hazir")
    return nil
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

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
mkdir alistirmalar/ders-2-2-2 -Force
cd alistirmalar/ders-2-2-2
go mod init ders-2-2-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **banner özelleştirme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Aşırı uzun banner yazdırmak | Operasyonel olarak kısa ve anlamlı tut |
| Hassas bilgiyi startup loguna basmak | Secret değerlerini maskele |

---

## 6. Mini Quiz

**S1:** Pre ve Post farkı nedir?

**S2:** Banner özelleştirme niye önemlidir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Biri startup mesajı öncesi, diğeri sonrası
**C2:** Gözlenebilirlik ve operasyon hızı sağlar

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Kendi proje banner standardını yaz: hangi bilgileri göstereceğini ve gizleyeceğini tabloya dök.

---

## Sonraki Ders

→ [Ders 2.2.3 — shutdown hook'ları](02-03-onpreshutdown-onpostshutdown-kapanis-sirasi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
