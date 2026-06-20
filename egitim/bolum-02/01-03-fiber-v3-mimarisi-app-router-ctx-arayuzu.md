# Ders 2.1.3 — Fiber v3 mimarisi: App, Router, Ctx arayüzü

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.1.2

---

## 1. Bu Nedir?

Fiber v3'te ana bina `App`, kat planı `Router`, o anki ziyaretçi kartı ise `Ctx` arayüzüdür.

| Bileşen | Sorumluluk |
|---|---|
| `App` | Yaşam döngüsü, konfigürasyon |
| `Router` | Path + method eşleme |
| `Ctx` | İstek/yanıt erişimi |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Mimariyi bilmeden yazılan kod, büyüyünce karmaşa üretir.
`Ctx` arayüzünü doğru anlamak, test ve adapter kullanımını kolaylaştırır.

---

## 3. Nasıl Yapılır?

```go
type UserHandler struct{}

func (h UserHandler) GetProfile(c fiber.Ctx) error {
    userID := c.Params("id")
    return c.JSON(fiber.Map{"user_id": userID, "layer": "handler"})
}

func main() {
    app := fiber.New()
    h := UserHandler{}
    api := app.Group("/api")
    api.Get("/users/:id", h.GetProfile)
    app.Listen(":3000")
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
mkdir alistirmalar/ders-2-1-3 -Force
cd alistirmalar/ders-2-1-3
go mod init ders-2-1-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Fiber v3 mimarisi: App, Router, Ctx arayüzü** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| `Ctx`'i global değişkende saklamak | Sadece istek kapsamı içinde kullan |
| Router yapılarını dağınık dosyalamak | Feature bazlı route kayıtları oluştur |

---

## 6. Mini Quiz

**S1:** `App` ile `Router` farkı nedir?

**S2:** `Ctx` neden interface olarak önemlidir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** App yaşam döngüsünü, Router eşlemeyi yönetir
**C2:** Uyarlama ve test esnekliği sağlar

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Katmanlı mini yapı kur (`handlers`, `routes`, `main`) ve tek endpoint üzerinden mimari akışı README'de anlat.

---

## Sonraki Ders

→ [Ders 2.1.4 — İlk uygulama](01-04-ilk-uygulama-hello-world.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
