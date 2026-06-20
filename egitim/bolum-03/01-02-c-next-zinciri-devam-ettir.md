# Ders 3.1.2 — `c.Next()` — zinciri devam ettir

🟢 **Seviye** | **Süre:** ~20 dk | **Modül:** Modül 3.1 | **Ön koşul:** Ders 3.1.1

---

## 1. Bu Nedir?

**`c.Next()`**, middleware zincirinde bir sonraki halkaya geçiş anahtarıdır.

Analoji: Güvenlikten geçmeden uçağa binemezsin. `c.Next()` = "sıradaki kontrol noktasına git".

---

## 2. Neden Lazım?

`c.Next()` çağırmazsan handler **hiç çalışmaz** — istek boşta kalır veya yanıt dönmez.

Ayrıca `c.Next()` **dönen hatayı** middleware'e geri taşır; loglama ve recover middleware'leri bu hatayı yakalar.

---

## 3. Nasıl Yapılır?

```go
app.Use(func(c fiber.Ctx) error {
    log.Println("→ önce")
    err := c.Next()
    log.Println("← sonra, status:", c.Response().StatusCode())
    return err // hatayı yukarı ilet
})

app.Get("/fail", func(c fiber.Ctx) error {
    return fiber.NewError(fiber.StatusBadRequest, "geçersiz istek")
})
```

| Durum | Davranış |
|-------|----------|
| `return c.Next()` | Zincir devam eder |
| `return nil` (Next yok) | Handler atlanır |
| `return err` | Hata yukarı taşınır; ErrorHandler devreye girer |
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
mkdir alistirmalar/ders-3-1-2 -Force
cd alistirmalar/ders-3-1-2
go mod init ders-3-1-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **zinciri devam ettir** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| `c.Next()` sonucunu yok saymak | `err := c.Next()` ile hatayı kontrol et veya ilet |
| Erken `return nil` ile zinciri kesmek | Auth middleware'de yetkisiz kullanıcıya `c.Next()` çağırma |
| Birden fazla `c.Next()` çağırmak | Her middleware'de en fazla bir kez çağır |

---

## 6. Mini Quiz

**S1:** Handler çalışması için ne gerekli?
**S2:** `c.Next()` hata döndürürse ne olur?
**S3:** İstek sonrası kod ne zaman çalışır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Middleware zincirinde `c.Next()` ile devam
**C2:** Middleware o hatayı `return` ile iletebilir
**C3:** `c.Next()` döndükten sonra

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

İki middleware yaz: biri istek süresini ölçsün, diğeri status 500 ise ek log bassın. Sırayı değiştirip çıktı farkını kaydet.

---

## Sonraki Ders

→ [Ders 3.1.3](01-03-global-grup-ve-route-bazli-middleware.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
