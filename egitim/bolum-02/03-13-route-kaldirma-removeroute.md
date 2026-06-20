# Ders 2.3.13 — Route kaldırma: RemoveRoute

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** 2.3.12

---

## 1. Bu Nedir?

`RemoveRoute`, runtime'da belirli route'u devreden çıkarma ihtiyacı için kullanılır.
Geçici özellik kapatma veya bakım modunda işe yarar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Feature flag geçişlerinde endpoint'i tamamen kaldırmak bazen daha güvenli ve nettir.

---

## 3. Nasıl Yapılır?

```go
r := app.Get("/beta/report", betaReport)
r.Name("beta.report")

// koşula bağlı kaldırma
_ = app.RemoveRoute("GET", "/beta/report")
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
mkdir alistirmalar/ders-2-3-13 -Force
cd alistirmalar/ders-2-3-13
go mod init ders-2-3-13
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Route kaldırma: RemoveRoute** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Kaldırma sonrası route ağacını düşünmemek | Gerekirse RebuildTree kullan |
| Kritik endpoint'i yanlışlıkla kaldırmak | Feature flag + audit log ile yönet |

---

## 6. Mini Quiz

**S1:** RemoveRoute hangi senaryoda işe yarar?

**S2:** Kaldırma sonrası ne kontrol edilmeli?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Runtime feature kapatma/bakım
**C2:** Route çözümleme ve test sonuçları

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Bakım modunda 2 endpoint kaldırıp operasyon sonrası geri ekleme prosedürü yaz.

---

## Sonraki Ders

→ [Ders 2.3.14 — RebuildTree](03-14-rebuildtree-route-agacini-yeniden-olustur.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
