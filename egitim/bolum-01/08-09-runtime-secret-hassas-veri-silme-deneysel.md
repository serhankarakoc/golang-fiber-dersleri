# Ders 1.8.9 — runtime/secret — hassas veri silme (deneysel)

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

`runtime/secret`, Go 1.26'da deneysel olarak eklenen pakettir. **Hassas veriyi** (parola, API anahtarı, oturum token'ı) bellekten güvenli şekilde silmek için tasarlandı.

Normal Go'da slice veya string içeriğini "silmen" garanti değildir:

```go
password := []byte("super-secret")
password = nil // sadece referans gider; eski byte'lar GC'ye kadar RAM'de kalabilir
```

`runtime/secret` bu veriyi **üzerine yazarak** (zeroing / wiping) temizlemeyi hedefler.

```
Hassas veri kullan  →  iş bitince  →  secret.Wipe / benzeri API  →  bellek temizlendi
```

**Deneysel:** API değişebilir. Release notes ve `go doc runtime/secret` ile güncel kal.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

| Risk | Açıklama |
|------|----------|
| Bellek dump | Crash core dump'ta parola sızabilir |
| Swap dosyası | RAM'deki veri diske yazılabilir |
| Side-channel | Eski buffer reuse ile veri kalıntısı |
| Compliance | PCI-DSS, SOC2 gibi standartlar bellek temizliği ister |

Fiber API'de login handler parolayı byte slice'a alır, hash'ler — hash sonrası ham parolanın bellekte kalması risk oluşturur.

---

## 3. Nasıl Yapılır?

### Temel kullanım (deneysel API)

```go
package main

import (
    "runtime/secret"
)

func handlePassword(rawPassword []byte) error {
    // Parolayı işle (hash vb.)
    defer secret.Wipe(rawPassword) // fonksiyon bitince belleği temizle

    hash, err := hashPassword(rawPassword)
    if err != nil {
        return err
    }
    _ = hash
    return nil
}

func hashPassword(p []byte) ([]byte, error) {
    // bcrypt veya argon2 — Modül 1.9'da detay
    return p, nil // placeholder
}
```

> API adları sürüme göre farklı olabilir. `go doc runtime/secret` ile doğrula.

### Fiber login handler

```go
func login(c fiber.Ctx) error {
    var req struct {
        Email    string `json:"email"`
        Password string `json:"password"`
    }
    if err := c.BodyParser(&req); err != nil {
        return fiber.ErrBadRequest
    }

    passBytes := []byte(req.Password)
    defer secret.Wipe(passBytes)

    // req.Password string'i ayrıca GC'de — mümkünse sadece []byte kullan
    if !verifyUser(req.Email, passBytes) {
        return fiber.ErrUnauthorized
    }
    return c.JSON(fiber.Map{"token": "..."})
}
```

### String sınırlaması

Go `string` immutable — içeriği yerinde silinemez. Hassas veriyi **`[]byte`** olarak tut; iş bitince wipe et.

```go
// Kötü — string wipe edilemez
pass := req.Password

// İyi
pass := []byte(req.Password)
defer secret.Wipe(pass)
```

### Derleme — deneysel paket

```powershell
go doc runtime/secret
go build .
```

Deneysel paketler varsayılan toolchain'de olabilir; build tag gerekebilir — release notes kontrol et.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `go doc runtime/secret` ile mevcut fonksiyonları listele.
2. Basit login fonksiyonu yaz; defer ile wipe ekle.
3. Wipe öncesi/sonrası (debug modda) buffer içeriğini kontrol et — sıfırlandığını doğrula.
4. String vs `[]byte` yaklaşımını kod review et.
5. Projende parola/token tutulan 3 yeri bul; wipe gerekli mi not düş.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| String'de hassas veri tutmak | `[]byte` kullan; wipe mümkün olsun |
| Wipe etmeden slice'ı pool'a geri koymak | Önce wipe, sonra pool — veya pool kullanma |
| Wipe = şifreleme sanmak | Wipe bellek temizliği; transit/at-rest encryption ayrı |
| Kopya buffer'ı unutmak | `append` veya `copy` ile oluşan kopyaları da temizle |
| Deneysel API'ye production kilidi | API stabilize olunca migration planı yap |

---

## 6. Mini Quiz

**S1:** `runtime/secret` ne amaçla eklendi?

**S2:** Neden `string` yerine `[]byte` tercih edilir?

**S3:** Wipe hangi tehditleri azaltır, hangilerini çözmez?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hassas verinin bellekten güvenli silinmesi (overwrite).

**C2:** String immutable'dır; içerik yerinde değiştirilemez/silinemez.

**C3:** Azaltır: bellek kalıntısı, dump/swap riski. Çözmez: network sniffing, loglara yazma, zayıf hash.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Fiber `/auth/login` endpoint'i.

- Parolayı `[]byte` olarak al
- Hash doğrulama (bcrypt placeholder kabul)
- `defer secret.Wipe(passBytes)`
- Güvenlik notu: string kullanılan yerler ve risk analizi (5 madde)

**Başarı kriteri:** Wipe'ın neden gerekli olduğunu ve string sınırlamasını açıklayabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.10 — pprof — CPU, memory, goroutine profili](08-10-pprof-cpu-memory-goroutine-profili.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
