# Ders 2.1.4 — İlk uygulama: Hello World

🟢 **Seviye:** Başlangıç  
**Süre:** 20 dk  
**Ön koşul:** 2.1.3

---

## 1. Bu Nedir?

Bu ders Fiber v3 ile sıfırdan çalışan ilk sunucuyu ayağa kaldırır.
Basit görünür ama import yolu, `Ctx` imzası ve `Listen` kullanımını doğru oturtur.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Temeli sağlam atmadan ileri konularda hata ayıklamak zorlaşır.
İlk çalışan örnek, ortamın doğru kurulduğunu da doğrular.

---

## 3. Nasıl Yapılır?

```go
package main

import "github.com/gofiber/fiber/v3"

func main() {
    app := fiber.New()
    app.Get("/", func(c fiber.Ctx) error {
        return c.SendString("Merhaba Fiber v3")
    })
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
mkdir alistirmalar/ders-2-1-4 -Force
cd alistirmalar/ders-2-1-4
go mod init ders-2-1-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **İlk uygulama: Hello World** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| `github.com/gofiber/fiber/v2` import etmek | v3 için doğru modül yolunu kullan |
| `func(c *fiber.Ctx)` imzası yazmak | v3 imzasını `func(c fiber.Ctx) error` tut |

---

## 6. Mini Quiz

**S1:** Hello World örneğinde en kritik üç satır nedir?

**S2:** `SendString` yerine ne zaman `JSON` kullanılır?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** New, route tanımı, Listen
**C2:** Yapısal veri dönerken

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`/`, `/ping`, `/version` olmak üzere üç endpoint ekle; her biri farklı cevap tipi dönsün (`text`, `json`).

---

## Sonraki Ders

→ [Ders 2.1.5 — fiber.Config](01-05-fiber-new-ve-fiber-config-tum-onemli-ayarlar.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
