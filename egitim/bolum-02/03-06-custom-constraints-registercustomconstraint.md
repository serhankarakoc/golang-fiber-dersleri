# Ders 2.3.6 — Custom constraints — RegisterCustomConstraint

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.3.5

---

## 1. Bu Nedir?

Yerleşik kurallar yetmezse `RegisterCustomConstraint` ile kendi constraint'ini yazarsın.
Örneğin Türkiye plaka kodu veya şirket içi ID formatı.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Domain'e özgü kurallar route seviyesinde yakalanınca handler daha temiz ve güvenli kalır.

---

## 3. Nasıl Yapılır?

```go
app.RegisterCustomConstraint("plate", func(value string) bool {
    // Basit örnek: iki haneli il kodu ile başlasın
    if len(value) < 2 { return false }
    return value[0] >= '0' && value[0] <= '9' && value[1] >= '0' && value[1] <= '9'
})

app.Get("/cars/:plate<plate>", func(c fiber.Ctx) error {
    return c.SendString("plaka: " + c.Params("plate"))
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
mkdir alistirmalar/ders-2-3-6 -Force
cd alistirmalar/ders-2-3-6
go mod init ders-2-3-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **RegisterCustomConstraint** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint fonksiyonunda pahalı regex kullanımı | Mümkünse hızlı doğrulama tercih et |
| Yan etki üreten constraint yazmak | Constraint saf fonksiyon olmalı |

---

## 6. Mini Quiz

**S1:** Custom constraint ne zaman gerekir?

**S2:** Constraint fonksiyonundan ne dönersin?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Yerleşik tipler domain kuralını karşılamadığında
**C2:** Geçerliyse true, değilse false

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`tenant` parametresi için custom constraint yaz; sadece izinli tenant kodları geçsin.

---

## Sonraki Ders

→ [Ders 2.3.7 — CheckConstraint](03-07-constraint-sistemi-checkconstraint-hata-mesajlari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
