# Ders 2.1.5 — fiber.New() ve fiber.Config — tüm önemli ayarlar

🟢 **Seviye:** Başlangıç  
**Süre:** 40 dk  
**Ön koşul:** 2.1.4

---

## 1. Bu Nedir?

`fiber.New(fiber.Config{...})`, uygulamanın davranış sözleşmesini belirler.

| Alan | Ne işe yarar? |
|---|---|
| `AppName` | Startup çıktısı/kimlik |
| `Immutable` | Body/params kopyalama güvenliği |
| `ErrorHandler` | Merkezi hata yanıtı |
| `EnablePrintRoutes` | Route tablosunu yazdırma |
| `BodyLimit` | Maksimum body boyutu |
| `StrictRouting` | `/x` ve `/x/` ayrımı |
| `CaseSensitive` | Path büyük/küçük harf hassasiyeti |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Doğru config, üretimde beklenmedik davranışları azaltır.
Yanlış bir `BodyLimit` veya `StrictRouting` ayarı bile API uyumluluğunu kırabilir.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{
    AppName:           "Siparis API v3",
    Immutable:         true,
    EnablePrintRoutes: true,
    BodyLimit:         4 * 1024 * 1024, // 4MB
    StrictRouting:     true,
    CaseSensitive:     false,
    ErrorHandler: func(c fiber.Ctx, err error) error {
        return c.Status(500).JSON(fiber.Map{"hata": err.Error(), "app": "Siparis API v3"})
    },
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
mkdir alistirmalar/ders-2-1-5 -Force
cd alistirmalar/ders-2-1-5
go mod init ders-2-1-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **tüm önemli ayarlar** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Prod'da varsayılan ErrorHandler ile detay sızdırmak | Merkezi ve kontrollü hata çıktısı tanımla |
| BodyLimit'i çok yüksek bırakmak | İhtiyaca göre sınırlandır |

---

## 6. Mini Quiz

**S1:** `Immutable` ve `BodyLimit` hangi riskleri azaltır?

**S2:** `StrictRouting=true` neyi değiştirir?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bellek aliasing ve aşırı payload riskini
**C2:** Slash sonu farklı path olarak ele alınır

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Kendi API'nin için config matrisi hazırla: geliştirme/prod için 6 kritik alanı tablo halinde karşılaştır.

---

## Sonraki Ders

→ [Ders 2.1.6 — Immutable](01-06-immutable-config-body-params-kopyalama.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
