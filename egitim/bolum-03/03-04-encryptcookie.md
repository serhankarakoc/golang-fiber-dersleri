# Ders 3.3.4 — EncryptCookie

🟡 **Seviye** | **Süre:** ~30 dk | **Modül:** Modül 3.3 | **Ön koşul:** Ders 3.3.3

---

## 1. Bu Nedir?

**EncryptCookie** middleware: Cookie AES şifreleme.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Gerçek API'lerde encryptcookie katmanı olmadan endpoint'ler saldırıya veya yetkisiz erişime açıktır.

---

## 3. Nasıl Yapılır?

### Kurulum

```bash
go get github.com/gofiber/fiber/v3/middleware/encryptcookie
```

### Minimal örnek (Fiber v3)

```go
package main

import (
    "log"

    "github.com/gofiber/fiber/v3"
    "github.com/gofiber/fiber/v3/middleware/encryptcookie"
)

func main() {
    app := fiber.New()
    app.Use(encryptcookie.New(encryptcookie.Config{
    Key: "32-byte-key........................",
}))
    app.Get("/protected", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"ok": true})
    })
    log.Fatal(app.Listen(":3000"))
}
```

### Yapılandırma seçenekleri (docs)

| Alan | Tip / Açıklama | Varsayılan |
|------|----------------|------------|
| `Key` | 32 byte AES key | zorunlu |
| `CookieName` | Şifrelenecek cookie | tümü |
| `Except` | Muaf cookie'ler | [] |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-3-3-4 -Force
cd alistirmalar/ders-3-3-4
go mod init ders-3-3-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **EncryptCookie** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Secret'ı koda gömmek | Ortam değişkeni kullan |
| HTTPS olmadan cookie auth | TLS zorunlu |
| Auth'u logger'dan önce | Observability için logger önce |

---

## 6. Mini Quiz

**S1:** EncryptCookie ne korur?
**S2:** Token/key nereden okunur?
**S3:** 401 vs 403?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Cookie AES şifreleme
**C2:** KeyLookup / TokenLookup config
**C3:** Kimlik yok vs yetki yok

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

EncryptCookie ile `/api/admin` route'unu koru; Postman koleksiyonu oluştur.

---

## Sonraki Ders

→ [Ders 3.3.5](03-05-session.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
