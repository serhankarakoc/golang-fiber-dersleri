# Ders 2.5.2 — Struct tag'leri: json, form, query, params, reqHeader, cookie

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.5.1

---

## 1. Bu Nedir?

Binding tag'leri kaynak eşlemesini belirler:

| Tag | Kaynak |
|---|---|
| `json` | JSON body |
| `form` | Form / multipart |
| `query` | Query string |
| `params` | Route param |
| `reqHeader` | İstek header |
| `cookie` | Cookie |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tek DTO farklı HTTP katmanlarından veri toplayabilir.
Tag isimlendirme Fiber v3 bind dokümantasyonuyla uyumlu olmalıdır.

---

## 3. Nasıl Yapılır?

```go
type SearchReq struct {
    Q      string `query:"q"`
    Page   int    `query:"page"`
    ID     string `params:"id"`
    APIKey string `reqHeader:"X-Api-Key"`
    Theme  string `cookie:"theme"`
}

app.Get("/items/:id/search", func(c fiber.Ctx) error {
    var req SearchReq
    if err := c.Bind().All(&req); err != nil {
        return err
    }
    return c.JSON(req)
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
mkdir alistirmalar/ders-2-5-2 -Force
cd alistirmalar/ders-2-5-2
go mod init ders-2-5-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Struct tag'leri: json, form, query, params, reqHeader, cookie** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| `header:"Auth"` tag (v2 alışkanlığı) | v3: `reqHeader:"Authorization"` |
| Tag adı ile gerçek param adını karıştırmak | Route `:userId` → `params:"userId"` |

---

## 6. Mini Quiz

**S1:** Route param tag?

**S2:** v3 header tag adı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `params:"id"`
**C2:** `reqHeader`

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Tüm tag türlerini kullanan tek struct ve integration test yaz.

---

## Sonraki Ders

→ [Ders 2.5.3 — Embedded struct binding](05-03-embedded-struct-binding.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
