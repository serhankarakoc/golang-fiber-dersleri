# Ders 4.5.7 — API key yönetimi

🔴 **Seviye:** İleri  
**Süre:** 30 dk  
**Ön koşul:** 4.5.6

---

## 1. Bu Nedir?

**API key**, makine-makine (M2M) entegrasyon için alternatif kimlik doğrulama. TaskFlow webhook veya CI entegrasyonu için `X-API-Key` header.

Key DB'de hash'li saklanır; plain key yalnızca oluşturulduğunda bir kez gösterilir.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

JWT kullanıcı oturumu içindir; uzun ömürlü servis hesabı için API key daha uygun. Revoke ve scope yönetilebilir.

---

## 3. Nasıl Yapılır?

```sql
CREATE TABLE api_keys (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id),
    key_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    scopes TEXT[] DEFAULT '{}',
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

```go
func APIKeyAuth(repo APIKeyRepository) fiber.Handler {
    return func(c fiber.Ctx) error {
        key := c.Get("X-API-Key")
        if key == "" {
            return c.Next() // veya 401 — policy
        }
        hash := sha256Hex(key)
        ak, err := repo.FindByHash(c.Context(), hash)
        if err != nil || (ak.ExpiresAt != nil && ak.ExpiresAt.Before(time.Now())) {
            return fiber.NewError(fiber.StatusUnauthorized, "geçersiz api key")
        }
        c.Locals("user_id", ak.UserID)
        c.Locals("scopes", ak.Scopes)
        return c.Next()
    }
}
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-5-7 -Force
cd alistirmalar/ders-4-5-7
go mod init ders-4-5-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **API key yönetimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| API key plain DB | SHA-256 hash sakla |
| Key'i loglamak | Asla loglama |
| Scope kontrolü yok | scopes array ile endpoint eşle |
| Rotation politikası yok | Expires_at + yenileme |

---

## 6. Mini Quiz

**S1:** API key vs JWT?

**S2:** Key hash neden?

**S3:** scopes ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Key M2M uzun ömür; JWT kullanıcı oturumu
**C2:** DB sızıntısında key kullanılamaz
**C3:** Key'in erişebildiği işlem kümesi

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

API key CRUD (admin): oluştur, listele, revoke. Scope: tasks:read, tasks:write.

---

## Sonraki Ders

→ [Ders 4.5.8 — OAuth2](05-08-oauth2-temelleri-opsiyonel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
