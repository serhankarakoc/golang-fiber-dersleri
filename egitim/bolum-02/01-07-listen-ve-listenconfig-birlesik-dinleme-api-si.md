# Ders 2.1.7 — Listen ve ListenConfig — birleşik dinleme API'si

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.1.6

---

## 1. Bu Nedir?

Fiber v3'te `Listen` artık zengin `ListenConfig` ile birlikte çalışır.
TLS, prefork ve startup mesajı gibi kontrol noktaları tek akışta yönetilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Sunucu ayağa kalkış davranışı üretimde kritiktir.
Tek noktadan yönetilen dinleme ayarları, ortama göre güvenli dağıtımı kolaylaştırır.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New()

cfg := fiber.ListenConfig{
    EnablePrefork: false,
    CertFile:      "./certs/server.crt",
    CertKeyFile:   "./certs/server.key",
}

app.Get("/ready", func(c fiber.Ctx) error { return c.SendStatus(204) })
app.Listen(":3443", cfg)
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
mkdir alistirmalar/ders-2-1-7 -Force
cd alistirmalar/ders-2-1-7
go mod init ders-2-1-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **birleşik dinleme API'si** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| TLS dosya yollarını relative bırakıp ortamda şaşırmak | Mutlak veya güvenli path yönetimi kullan |
| Prefork'u Windows'ta Linux gibi beklemek | OS davranış farklarını kontrol et |

---

## 6. Mini Quiz

**S1:** `ListenConfig` içinde TLS için hangi alanlar gerekir?

**S2:** Prefork neyi amaçlar?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `CertFile` ve `CertKeyFile`
**C2:** Çoklu process ile yük dağıtımı

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

`dev` ve `prod` için iki ayrı `ListenConfig` profili yaz; hangi ortamda hangi alanın niye açık olduğunu belgeye yaz.

---

## Sonraki Ders

→ [Ders 2.1.8 — app.Listener](01-08-listener-ozel-listener.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
