# Ders 4.5.3 — Token yenileme (refresh token)

🔴 **Seviye:** İleri  
**Süre:** 35 dk  
**Ön koşul:** 4.5.2

---

## 1. Bu Nedir?

**Access token** kısa ömürlü (15dk); **refresh token** uzun ömürlü (7 gün) ve sadece yeni access token almak için kullanılır.

Refresh token Redis veya DB'de hash'li saklanır; revoke edilebilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Uzun access token çalındığında uzun süre geçerli kalır. Kısa access + refresh dengesi güvenlik ve UX sağlar.

---

## 3. Nasıl Yapılır?

```go
func (s *AuthService) Login(ctx context.Context, email, password string) (*TokenPair, error) {
    // ... doğrulama
    access, _ := s.signAccess(user)
    refresh := generateSecureToken(32)
    refreshHash := hashToken(refresh)

    _ = s.rdb.Set(ctx,
        fmt.Sprintf("taskflow:refresh:%s", refreshHash),
        fmt.Sprintf("%d", user.ID),
        7*24*time.Hour,
    ).Err()

    return &TokenPair{AccessToken: access, RefreshToken: refresh, ExpiresIn: 900}, nil
}

func (s *AuthService) Refresh(ctx context.Context, refreshToken string) (*TokenPair, error) {
    hash := hashToken(refreshToken)
    uid, err := s.rdb.Get(ctx, fmt.Sprintf("taskflow:refresh:%s", hash)).Result()
    if err == redis.Nil {
        return nil, ErrInvalidRefresh
    }
    user, _ := s.userRepo.GetByID(ctx, parseInt64(uid))
    access, _ := s.signAccess(user)
    return &TokenPair{AccessToken: access, ExpiresIn: 900}, nil
}

// POST /v1/auth/refresh { "refresh_token": "..." }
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
mkdir alistirmalar/ders-4-5-3 -Force
cd alistirmalar/ders-4-5-3
go mod init ders-4-5-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Token yenileme (refresh token)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Refresh token'ı JWT payload'da sonsuz | Ayrı token; revoke edilebilir sakla |
| Refresh rotation yok | Her refresh'te yeni refresh ver (opsiyonel) |
| Refresh'i localStorage (XSS) | HttpOnly cookie alternatif değerlendir |
| Logout'ta refresh silmemek | Redis'ten Del |

---

## 6. Mini Quiz

**S1:** Access vs refresh?

**S2:** Refresh nerede saklanır?

**S3:** Revoke nasıl?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Access API'ye; refresh yeni access için
**C2:** Redis/DB hash; client'ta opaque string
**C3:** Redis key sil

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Refresh endpoint + logout (refresh invalidate). Token rotation implement et.

---

## Sonraki Ders

→ [Ders 4.5.4 — Auth middleware](05-04-middleware-ile-route-koruma.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
