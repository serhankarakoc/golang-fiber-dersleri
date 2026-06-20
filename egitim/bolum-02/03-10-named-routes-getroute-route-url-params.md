# Ders 2.3.10 — Named routes — GetRoute, route.URL(params)

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.3.9

---

## 1. Bu Nedir?

Named route, path üretimini string birleştirme yerine tanımlı route isminden yapar.
`GetRoute` ve `route.URL(...)` ile güvenli link üretirsin.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Hard-coded URL'ler refactor sırasında sessizce kırılır.
İsim bazlı üretim, değişiklik maliyetini düşürür.

---

## 3. Nasıl Yapılır?

```go
r := app.Get("/users/:id<int>", getUser)
r.Name("user.show")

app.Get("/links/:id<int>", func(c fiber.Ctx) error {
    route := app.GetRoute("user.show")
    url := route.URL("id", c.Params("id"))
    return c.JSON(fiber.Map{"user_url": url})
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
mkdir alistirmalar/ders-2-3-10 -Force
cd alistirmalar/ders-2-3-10
go mod init ders-2-3-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **GetRoute, route.URL(params)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Route ismi çakışması | İsimlendirme konvansiyonu belirle (`domain.action`) |
| Parametre anahtarını yanlış vermek | URL üretirken route param adını birebir kullan |

---

## 6. Mini Quiz

**S1:** Named route neden güvenlidir?

**S2:** `GetRoute` ne döndürür?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Path değişse de isme göre URL üretebilirsin
**C2:** İsimle kayıtlı route nesnesini

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Projende iki route'a isim ver ve bir endpoint içinde dinamik link üret.

---

## Sonraki Ders

→ [Ders 2.3.11 — Domain routing](03-11-domain-routing-app-domain-api-example-com.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
