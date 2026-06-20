# Ders 2.4.13 — Attachment, Download — dosya indirme

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.4.12

---

## 1. Bu Nedir?

`Attachment` dosyayı inline/attachment header ile sunar; `Download` indirme dialogunu tetikler.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Rapor, fatura, export gibi çıktılarda doğru Content-Disposition istemci davranışını belirler.

---

## 3. Nasıl Yapılır?

```go
app.Get("/report.pdf", func(c fiber.Ctx) error {
    return c.Download("./files/report.pdf", "rapor-2026.pdf")
})

app.Get("/inline.png", func(c fiber.Ctx) error {
    return c.SendFile("./assets/logo.png", fiber.SendFile{
        ContentDisposition: "inline",
    })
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
mkdir alistirmalar/ders-2-4-13 -Force
cd alistirmalar/ders-2-4-13
go mod init ders-2-4-13
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **dosya indirme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Dosya yolunu kullanıcı girdisinden almak | Path traversal riski — whitelist kullan |
| Büyük dosyada tümünü belleğe yüklemek | `SendFile` streaming tercih et |

---

## 6. Mini Quiz

**S1:** Download vs inline farkı?

**S2:** Güvenli dosya sunumu kuralı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Download attachment; inline tarayıcıda gösterir
**C2:** Kullanıcı path'ini doğrudan birleştirme

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

UUID ile erişilen güvenli indirme endpoint'i yaz; geçersiz ID'de 404.

---

## Sonraki Ders

→ [Ders 2.4.14 — SendFile ve byte-range](04-14-sendfile-byte-range-guvenli-dosya-sunumu.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
