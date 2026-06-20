# Ders 2.1.6 — Immutable config — body/params kopyalama

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.1.5

---

## 1. Bu Nedir?

`Immutable`, `Ctx` içindeki geçici buffer'ları güvenli kullanman için kopyalama stratejisi uygular.
Özellikle body ve parametre değerlerini handler dışında saklıyorsan kritik hale gelir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kopyalamadan saklanan referanslar sonraki isteklerde bozulabilir.
Bu, nadir görünen ama çok zor yakalanan veri tutarsızlığı hatalarına yol açar.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{Immutable: true})

app.Post("/echo/:id", func(c fiber.Ctx) error {
    id := c.Params("id")      // immutable açıkken güvenli kopya
    body := string(c.Body())  // kopyalanmış içerik
    return c.JSON(fiber.Map{"id": id, "body": body})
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
mkdir alistirmalar/ders-2-1-6 -Force
cd alistirmalar/ders-2-1-6
go mod init ders-2-1-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **body/params kopyalama** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Body bytes'ını global slice'ta tutmak | Gerekirse explicit copy al |
| Immutable açınca her şeyi bedava sanmak | Kopyalama maliyeti olduğunu unutma |

---

## 6. Mini Quiz

**S1:** Immutable'ın temel amacı nedir?

**S2:** Ne zaman özellikle gerekir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Geçici buffer referans riskini azaltmak
**C2:** Veriyi handler ömrü dışına taşıdığında

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Aynı endpoint için immutable açık/kapalı iki profil üret; bellek ve doğruluk farklarını kısa raporla.

---

## Sonraki Ders

→ [Ders 2.1.7 — Listen ve ListenConfig](01-07-listen-ve-listenconfig-birlesik-dinleme-api-si.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
