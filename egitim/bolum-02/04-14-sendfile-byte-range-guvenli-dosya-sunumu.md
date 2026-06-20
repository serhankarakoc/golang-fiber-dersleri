# Ders 2.4.14 — SendFile — byte-range, güvenli dosya sunumu

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.13

---

## 1. Bu Nedir?

`SendFile` statik dosyayı verimli sunar; HTTP Range (206 Partial Content) desteği video/ses seek için kritiktir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Büyük medya dosyalarında tam indirme gereksiz bant genişliği harcar.
Byte-range olmadan video player seek yapamaz.

---

## 3. Nasıl Yapılır?

```go
app.Get("/media/*", func(c fiber.Ctx) error {
    path := c.Params("*")
    safe := filepath.Clean(filepath.Join("./public", path))
    if !strings.HasPrefix(safe, filepath.Clean("./public")) {
        return fiber.NewError(fiber.StatusForbidden, "gecersiz path")
    }
    return c.SendFile(safe, fiber.SendFile{
        Compress: true,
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
mkdir alistirmalar/ders-2-4-14 -Force
cd alistirmalar/ders-2-4-14
go mod init ders-2-4-14
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **byte-range, güvenli dosya sunumu** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Path traversal koruması olmadan SendFile | Join + prefix kontrolü şart |
| Compress'i zaten sıkıştırılmış dosyada açmak | Gereksiz CPU — dosya tipine göre karar ver |

---

## 6. Mini Quiz

**S1:** 206 status ne anlama gelir?

**S2:** SendFile neden hızlı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Partial Content — range isteği karşılandı
**C2:** Kernel sendfile benzeri zero-copy yolları kullanabilir

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Güvenli static file server yaz; Range, Compress ve cache header'larını test et.

---

## Sonraki Ders

→ [Ders 2.4.15 — SendStream](04-15-sendstream-sendstreamwriter-buffered-streaming.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
