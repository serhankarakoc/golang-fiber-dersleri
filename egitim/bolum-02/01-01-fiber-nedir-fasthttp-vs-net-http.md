# Ders 2.1.1 — Fiber nedir? fasthttp vs net/http

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** Temel Go HTTP bilgisi

---

## 1. Bu Nedir?

Fiber, Go için yüksek performanslı bir web framework'tür ve `fasthttp` üstüne kuruludur.

**Benzetme:** `net/http` bir şehir içi otobüs gibiyse, Fiber kısa mesafe için optimize edilmiş metro hattı gibidir.

| Katman | Fiber v3 | Klasik net/http |
|---|---|---|
| Çekirdek | `fasthttp` | stdlib |
| Hedef | Düşük gecikme, yüksek throughput | Taşınabilirlik, sadelik |
| API stili | Express benzeri | HandlerFunc odaklı |


---

## 2. Neden Lazım?

Ne kullandığını bilmezsen ölçekleme anında yanlış beklentiye girersin.
`fasthttp` tabanlı yaklaşım, düşük allocation ve hızlı routing ile özellikle API servislerinde fark yaratır.

---

## 3. Nasıl Yapılır?

```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/engine", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{
            "framework": "fiber v3",
            "core":      "fasthttp",
        })
    })
    app.Listen(":3000")
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-1-1 -Force
cd alistirmalar/ders-2-1-1
go mod init ders-2-1-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Fiber nedir? fasthttp vs net/http** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Fiber'ı net/http drop-in replacement sanmak | Mimari farkları ve adapter ihtiyacını not et |
| Performansı sadece benchmark ile yorumlamak | Gerçek trafik paterniyle ölçüm yap |

---

## 6. Mini Quiz

**S1:** Fiber hangi çekirdek kütüphaneyi kullanır?

**S2:** net/http yerine Fiber seçimi en çok neyi etkiler?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** fasthttp
**C2:** Performans profili ve API kullanım stilini

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Aynı JSON çıktısını hem Fiber hem `net/http` ile üret; satır sayısı, okunabilirlik ve ortalama cevap süresi için kısa karşılaştırma tablosu hazırla.

---

## Sonraki Ders

→ [Ders 2.1.2 — Express.js benzeri API](01-02-express-js-benzeri-api-route-middleware-handler-zinciri.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
