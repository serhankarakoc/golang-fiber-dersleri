# Ders 2.4.20 — OverrideParam — parametre geçersiz kılma

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.19

---

## 1. Bu Nedir?

`OverrideParam`, route'tan gelen parametreyi handler içinde geçici olarak değiştirmeni sağlar; downstream handler/middleware aynı istekte yeni değeri görür.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Alias route, legacy ID mapping ve internal rewrite senaryolarında temiz çözüm sunar.
Global değişken veya request mutasyonu yerine resmi API kullanılır.

---

## 3. Nasıl Yapılır?

```go
app.Get("/users/:id", func(c fiber.Ctx) error {
    if c.Params("id") == "me" {
        c.OverrideParam("id", "42") // oturumdaki gercek kullanici
    }
    return c.JSON(fiber.Map{"effective_id": c.Params("id")})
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
mkdir alistirmalar/ders-2-4-20 -Force
cd alistirmalar/ders-2-4-20
go mod init ders-2-4-20
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **parametre geçersiz kılma** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Override'ı response sonrası çağırmak | Handler başında, okumadan önce uygula |
| Güvenlik kontrolünü atlayarak me→başka ID map | Yetki doğrulaması şart |

---

## 6. Mini Quiz

**S1:** OverrideParam ne yapar?

**S2:** `/users/me` pattern'i için tipik kullanım?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Route param değerini istek içinde değiştirir
**C2:** me → gerçek user ID

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Legacy numeric ID'yi UUID'ye map eden middleware + OverrideParam kombinasyonu yaz.

---

## Sonraki Ders

→ [Ders 2.4.21 — GetBytes/GetString](04-21-getbytes-getstring-immutable-buffer-yardimcilari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
