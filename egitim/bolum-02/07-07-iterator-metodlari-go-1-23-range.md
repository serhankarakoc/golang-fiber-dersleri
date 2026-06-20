# Ders 2.7.7 — Iterator metodları (Go 1.23+ range)

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.7.6

---

## 1. Bu Nedir?

Fiber v3 client Go 1.23+ iterator/range desteği sunar; header, cookie, redirect chain gibi koleksiyonlar `range` ile dolaşılabilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Index-based loop yerine modern Go range sözdizimi okunabilirliği artırır.
Yanlış indeks sınırı hatası azalır.

---

## 3. Nasıl Yapılır?

```go
resp, err := cc.Get("/headers-echo")
if err != nil { return err }
defer resp.Close()

// Ornek: response header iterator (API dokumantasyonuna gore)
for name, value := range resp.Header.All() {
    fmt.Println(name, value)
}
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
mkdir alistirmalar/ders-2-7-7 -Force
cd alistirmalar/ders-2-7-7
go mod init ders-2-7-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Iterator metodları (Go 1.23+ range)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Go 1.22'de iterator API kullanmak | Go sürümünü go.mod'da kontrol et |
| Iterator sırasına bağlı logic | Sıra garantisi yoksa map gibi davran |

---

## 6. Mini Quiz

**S1:** Iterator avantajı?

**S2:** Minimum Go sürümü?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Modern range, daha az boilerplate
**C2:** 1.23+ (iterator desteği)

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Response header ve cookie iterator'ını loglayan debug helper yaz.

---

## Sonraki Ders

→ [Ders 2.7.8 — Retry addon](07-08-retry-addon-otomatik-yeniden-deneme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
