# Ders 1.9.2 — crypto/bcrypt / golang.org/x/crypto/argon2 — parola hash

🔴 **Seviye:** İleri  
**Süre:** ~50 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

Parolalar **asla düz metin** saklanmaz. **Hash fonksiyonu** tek yönlü dönüşüm yapar; geri çevrilemez. Go'da iki yaygın seçenek:

| Algoritma | Paket | Özellik |
|-----------|-------|---------|
| bcrypt | `golang.org/x/crypto/bcrypt` | Cost factor, olgun, yaygın |
| Argon2 | `golang.org/x/crypto/argon2` | Bellek-hard, modern, OWASP önerisi |

```
Kayıt   →  parola + salt  →  hash  →  veritabanına hash sakla
Giriş   →  parola  →  aynı hash fonksiyonu  →  hash karşılaştır
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Veritabanı sızıntısında:

- MD5/SHA256 hızlı → saniyede milyarlarca deneme (GPU)
- bcrypt/argon2 yavaş + salt → brute-force pahalı

Fiber login API'si parolayı hash'lemeden saklarsa GDPR ihlali ve hesap ele geçirme riski.

**Argon2id** yeni projelerde tercih; mevcut bcrypt hash'leri migrate edilebilir.

---

## 3. Nasıl Yapılır?

### bcrypt — kayıt ve doğrulama

```go
import "golang.org/x/crypto/bcrypt"

func hashPassword(password string) (string, error) {
    bytes, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
    return string(bytes), err
}

func checkPassword(password, hash string) bool {
    err := bcrypt.CompareHashAndPassword([]byte(hash), []byte(password))
    return err == nil
}
```

### Argon2id — önerilen parametreler

```go
import (
    "crypto/rand"
    "encoding/base64"
    "golang.org/x/crypto/argon2"
)

type ArgonParams struct {
    Time    uint32
    Memory  uint32
    Threads uint8
    KeyLen  uint32
}

var defaultParams = ArgonParams{
    Time: 3, Memory: 64 * 1024, Threads: 4, KeyLen: 32,
}

func hashArgon2(password string) (encoded string, err error) {
    salt := make([]byte, 16)
    if _, err := rand.Read(salt); err != nil {
        return "", err
    }
    hash := argon2.IDKey([]byte(password), salt,
        defaultParams.Time, defaultParams.Memory,
        defaultParams.Threads, defaultParams.KeyLen)
    b64Salt := base64.RawStdEncoding.EncodeToString(salt)
    b64Hash := base64.RawStdEncoding.EncodeToString(hash)
    return "$argon2id$v=19$m=" + fmt.Sprint(defaultParams.Memory) +
        ",t=" + fmt.Sprint(defaultParams.Time) +
        ",p=" + fmt.Sprint(defaultParams.Threads) +
        "$" + b64Salt + "$" + b64Hash, nil
}
```

### Fiber register/login

```go
app.Post("/auth/register", func(c fiber.Ctx) error {
    var req struct {
        Email    string `json:"email"`
        Password string `json:"password"`
    }
    if err := c.BodyParser(&req); err != nil {
        return fiber.ErrBadRequest
    }
    hash, err := hashPassword(req.Password)
    if err != nil {
        return fiber.ErrInternalServerError
    }
    // DB'ye email + hash kaydet
    _ = hash
    return c.SendStatus(fiber.StatusCreated)
})

app.Post("/auth/login", func(c fiber.Ctx) error {
    // DB'den hash al, checkPassword ile doğrula
    return c.JSON(fiber.Map{"ok": true})
})
```

### Timing attack — sabit süre mesaj

```go
// Kötü — kullanıcı var/yok farkı sızdırır
if !userExists(email) {
    return fiber.ErrUnauthorized
}

// İyi — her zaman hash karşılaştır (dummy hash ile)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. bcrypt ile parola hash'le; `$2a$` prefix'ini gözlemle.
2. Yanlış parolada `CompareHashAndPassword` hatasını yakala.
3. Argon2id hash üret; salt'ın her seferinde farklı olduğunu doğrula.
4. Cost/memory artırınca hash süresinin uzadığını benchmark'la.
5. Fiber register + login akışını mock DB ile bağla.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| SHA256 tek başına parola hash | bcrypt veya argon2 kullan |
| Düşük bcrypt cost (4–6) | DefaultCost (10) minimum; sunucuya göre 12–14 |
| Parolayı loglamak | Asla loglama; `runtime/secret` ile wipe (1.8.9) |
| Timing leak (user enumeration) | Sabit süre yanıt pattern'i |
| Argon2 parametrelerini kopyala-yapıştır | Sunucu RAM/CPU'ya göre ayarla |

---

## 6. Mini Quiz

**S1:** Parola neden düz metin saklanmaz?

**S2:** bcrypt'te "cost" ne işe yarar?

**S3:** Argon2id'nin SHA256'a göre avantajı nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** DB sızıntısında tüm parolalar açığa çıkar; hash geri çevrilemez (yavaş brute-force gerekir).

**C2:** Hash hesaplama maliyetini artırır; brute-force'u yavaşlatır.

**C3:** Bellek-hard — GPU/ASIC ile paralel kırma zorlaşır; modern OWASP önerisi.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Fiber auth modülü.

- Register: bcrypt veya argon2id hash
- Login: hash karşılaştırma
- In-memory map "DB" yeterli
- Güvenlik checklist: salt, cost, log yasağı, timing (5 madde)

**Başarı kriteri:** Aynı paroladan farklı hash üretildiğini ve doğru parolayla login çalıştığını gösterebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.3 — crypto/tls — post-quantum key exchange (varsayılan)](09-03-crypto-tls-post-quantum-key-exchange-varsayilan.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
