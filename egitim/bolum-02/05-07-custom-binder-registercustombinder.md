# Ders 2.5.7 — Custom binder: RegisterCustomBinder

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.5.6

---

## 1. Bu Nedir?

`fiber.RegisterCustomBinder` ile özel format (Protobuf, TOML, domain-specific) veya ek doğrulama katmanı eklersin.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Standart JSON/XML dışı formatlar veya kurumsal envelope yapıları custom binder gerektirir.

---

## 3. Nasıl Yapılır?

```go
type TOMLBody struct {
    Name string `toml:"name"`
}

func init() {
    fiber.RegisterCustomBinder("application/toml", func(c fiber.Ctx, out any) error {
        return toml.Unmarshal(c.Body(), out)
    })
}

app.Post("/toml", func(c fiber.Ctx) error {
    var in TOMLBody
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    return c.JSON(in)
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
mkdir alistirmalar/ders-2-5-7 -Force
cd alistirmalar/ders-2-5-7
go mod init ders-2-5-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Custom binder: RegisterCustomBinder** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Binder'da panic fırlatmak | error döndür, Fiber ErrorHandler'a bırak |
| Content-Type eşlemesini belirsiz bırakmak | MIME string'ini dokümante et |

---

## 6. Mini Quiz

**S1:** Custom binder kaydı?

**S2:** Ne zaman gerekir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `RegisterCustomBinder(mime, fn)`
**C2:** Standart format dışı body parse

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`application/x-msgpack` veya kurumsal JSON envelope için custom binder yaz.

---

## Sonraki Ders

→ [Ders 2.5.8 — XMLDecoder config](05-08-xmldecoder-config-3-parti-xml-kutuphanesi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
