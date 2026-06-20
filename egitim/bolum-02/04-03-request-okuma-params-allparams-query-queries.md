# Ders 2.4.3 — Request okuma: Params, AllParams, Query, Queries

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.2

---

## 1. Bu Nedir?

Path parametreleri `Params`/`AllParams`, sorgu dizgisi `Query`/`Queries` ile okunur.

| Metod | Kullanım |
|---|---|
| `Params("id")` | Tek route parametresi |
| `AllParams()` | Tüm route parametreleri map |
| `Query("page")` | Tek query değeri |
| `Queries()` | Tüm query çiftleri |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

REST API'lerde filtreleme, sayfalama ve kaynak kimliği bu okuma katmanına dayanır.
Yanlış kaynaktan okumak (query yerine param) sessiz bug üretir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/users/:id/posts/:postId", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "id":      c.Params("id"),
        "postId":  c.Params("postId"),
        "all":     c.AllParams(),
        "page":    c.Query("page", "1"),
        "filters": c.Queries(),
    })
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-4-3 -Force
cd alistirmalar/ders-2-4-3
go mod init ders-2-4-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Request okuma: Params, AllParams, Query, Queries** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Query'de varsayılan değer vermemek | `Query("page", "1")` gibi fallback kullan |
| Wildcard route'ta param adını karıştırmak | Route tanımındaki isimle `Params` anahtarını eşle |

---

## 6. Mini Quiz

**S1:** `:id` değeri hangi metodla okunur?

**S2:** `Queries()` ne döndürür?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.Params("id")`
**C2:** Tüm query anahtar-değer çiftlerini

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Sayfalama (`page`, `limit`) ve sıralama (`sort`, `order`) query'lerini okuyup JSON meta objesi dön.

---

## Sonraki Ders

→ [Ders 2.4.4 — Headers ve Req/Res API](04-04-headers-getreqheaders-req-res-api.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
