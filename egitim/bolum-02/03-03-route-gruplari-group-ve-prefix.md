# Ders 2.3.3 — Route grupları (Group) ve prefix

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** 2.3.2

---

## 1. Bu Nedir?

`Group`, ortak prefix ve middleware altında route kümeleri oluşturur.
`/api/v1`, `/admin` gibi bölümlerde düzen sağlar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Büyüyen API'de route dağınıklığı teknik borç üretir.
Gruplama ile yetki, sürümleme ve gözlenebilirlik sadeleşir.

---

## 3. Nasıl Yapılır?

```go
api := app.Group("/api")
v1 := api.Group("/v1")

v1.Get("/users", listUsers)
v1.Post("/users", createUser)

admin := app.Group("/admin", authMiddleware)
admin.Get("/stats", adminStats)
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
mkdir alistirmalar/ders-2-3-3 -Force
cd alistirmalar/ders-2-3-3
go mod init ders-2-3-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Route grupları (Group) ve prefix** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Çok derin group zinciri kurmak | Okunabilir olacak kadar katman kullan |
| Prefix sonu slash karmaşası | StrictRouting ayarıyla birlikte planla |

---

## 6. Mini Quiz

**S1:** Group'un iki ana faydası nedir?

**S2:** Sürümleme için tipik kullanım?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Prefix tekrarı azaltması ve ortak middleware
**C2:** `/api/v1`, `/api/v2` grupları

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

v1 ve v2 için ayrı grup aç; aynı kaynak için farklı response şeması uygula.

---

## Sonraki Ders

→ [Ders 2.3.4 — Parametreler](03-04-route-parametreleri-id-wildcard-plus.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
