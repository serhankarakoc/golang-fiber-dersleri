# Ders 2.2.1 — app.Hooks() — ne işe yarar?

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 2.1.11

---

## 1. Bu Nedir?

`app.Hooks()` yaşam döngüsü olaylarına fonksiyon bağlamanı sağlar.
Başlangıç/kapanış adımlarını route kodundan ayırarak temiz mimari sunar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Uygulama açılışında bağlantı hazırlama, kapanışta kaynak boşaltma gibi işler kritik ama route'lardan bağımsızdır.
Hook mekanizması bu sorumluluğu doğru katmana taşır.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New()
h := app.Hooks()

h.OnPreStartupMessage(func() error {
    fmt.Println("startup oncesi hazirlik")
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
mkdir alistirmalar/ders-2-2-1 -Force
cd alistirmalar/ders-2-2-1
go mod init ders-2-2-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **ne işe yarar?** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hook içinde panic fırlatıp kontrolsüz kapanmak | Hata döndür ve merkezi logla |
| İş mantığını hook'a taşımak | Hook'u sadece yaşam döngüsü işleri için kullan |

---

## 6. Mini Quiz

**S1:** `app.Hooks()` hangi problemi çözer?

**S2:** Hook ile route handler arasındaki temel fark?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Yaşam döngüsü olaylarını yönetir
**C2:** Biri sistem olayı, diğeri istek olayıdır

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Projene `OnPreStartupMessage` ve `OnPostShutdown` ekleyip hangi sırada çalıştıklarını loglarla doğrula.

---

## Sonraki Ders

→ [Ders 2.2.2 — startup message hook'ları](02-02-onprestartupmessage-onpoststartupmessage-banner-ozellestirme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
