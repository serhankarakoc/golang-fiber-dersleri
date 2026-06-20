# Ders 9.7 — Feature Flag Yönetimi

🏆 **Seviye:** Uzman  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 8.5

---

## 1. Bu Nedir?

**Feature flag (özellik bayrağı)**, kodu deploy etmeden özelliği açıp kapatmayı sağlar.

```go
if flags.IsEnabled("sse_notifications", userID) {
    enableSSE()
}
```

Türler: release flag, experiment (A/B), ops flag (kill switch), permission flag.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Trunk-based development: yarım özellik main'de, flag kapalı
- Canary: %5 kullanıcıya yeni UI
- Acil kapatma: SSE sorunlu → flag off, deploy yok
- Tenant bazlı özellik (enterprise plan)

---

## 3. Nasıl Yapılır?

### Basit env-based

```go
type Flags struct {
    SSENotifications bool
    NewBoardUI       bool
}

func LoadFlags() Flags {
    return Flags{
        SSENotifications: os.Getenv("FF_SSE") == "true",
        NewBoardUI:       os.Getenv("FF_NEW_BOARD") == "true",
    }
}
```

### Yüzde rollout

```go
func (f *Flags) IsEnabledForUser(flag string, userID uuid.UUID) bool {
    if !f.global[flag] {
        return false
    }
    pct := f.rollout[flag] // 0-100
    hash := crc32.ChecksumIEEE([]byte(userID.String() + flag))
    return int(hash%100) < pct
}
```

### Redis-backed (dinamik)

```go
func (f *RedisFlags) IsEnabled(ctx context.Context, flag string) (bool, error) {
    val, err := f.redis.Get(ctx, "ff:"+flag).Result()
    return val == "true", err
}
```

### Fiber middleware

```go
func FeatureFlag(flags *Flags, name string) fiber.Handler {
    return func(c fiber.Ctx) error {
        if !flags.IsEnabled(name) {
            return fiber.NewError(fiber.StatusNotFound, "özellik aktif değil")
        }
        return c.Next()
    }
}

app.Get("/events", FeatureFlag(flags, "sse"), sseHandler.Stream)
```

### Araçlar

- **LaunchDarkly, Unleash, Flagsmith** — self-hosted Unleash açık kaynak
- **Basit:** env + Redis yeterli MVP
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-7 -Force
cd alistirmalar/ders-9-7
go mod init ders-9-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Feature Flag Yönetimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Flag kalıcı kalır | Flag retirement planı |
| Çok fazla flag | Teknik borç; temizle |
| Flag olmadan yarım özellik main'e | Her yarım özellik flag arkasında |
| Tutarsız default | Dokümante default + prod güvenli |
| Test'te flag unutmak | Test helper: tüm flag açık/kapalı set |

---

## 6. Mini Quiz

**S1:** Kill switch ne?

**S2:** Yüzde rollout neden hash kullanır?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Ops flag; production'da özelliği anında kapatma.

**C2:** Aynı kullanıcı tutarlı sonuç alır (sticky).

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Feature flag paketi + SSE endpoint'ine flag bağla + rollout testi.

---

## Sonraki Ders

→ [Ders 9.8 — Blue-green ve canary deployment](09-08-blue-green-ve-canary-deployment.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
