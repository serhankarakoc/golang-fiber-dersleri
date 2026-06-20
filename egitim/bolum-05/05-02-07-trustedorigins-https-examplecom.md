# Ders 5.2.7 — TrustedOrigins — `https://*.example.com`

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Ders 5.2.6

---

## 1. Bu Nedir?

**TrustedOrigins**, CORS ve CSRF middleware'lerinin güveneceği origin listesidir. `fiber.Config.TrustedOrigins` ile verilir; wildcard destekler (`https://*.example.com`).

Origin = scheme + host + port; tarayıcı güvenlik modelinin temel birimidir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Yanlış origin config:

- CSRF koruması bypass veya legit istek reddi
- CORS preflight hataları
- Multi-tenant SaaS'ta tenant izolasyonu

---

## 3. Nasıl Yapılır?

```go
app := fiber.New(fiber.Config{
    TrustedOrigins: []string{
        "https://app.example.com",
        "https://*.staging.example.com",
        "http://localhost:5173", // dev only
    },
})

app.Use(cors.New(cors.Config{
    AllowOrigins:     []string{"https://app.example.com"},
    AllowCredentials: true,
}))

app.Use(csrf.New(csrf.Config{
    // TrustedOrigins CSRF token doğrulamasında kullanılır
}))
```

### Wildcard kuralları

| Pattern | Eşleşir |
|---------|---------|
| `https://*.example.com` | `https://api.example.com` |
| `http://localhost:3000` | Tam eşleşme (dev) |

Prod'da `*` ile tüm origin açma — güvenlik riski.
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
mkdir alistirmalar/ders-5-2-7 -Force
cd alistirmalar/ders-5-2-7
go mod init ders-5-2-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`https://*.example.com`** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| AllowOrigins: * + credentials | Tarayıcı reddeder — explicit origin |
| HTTP origin prod'da | HTTPS zorunlu |
| Wildcard fazla geniş | *.example.com vs * |
| CSRF + CORS origin uyumsuzluğu | Aynı listeyi senkron tut |

---

## 6. Mini Quiz

**S1:** TrustedOrigins ne için?

**S2:** Wildcard örneği?

**S3:** Credentials ile * kullanılır mı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** CORS/CSRF origin doğrulama
**C2:** `https://*.example.com`
**C3:** Hayır

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

dev/staging/prod TrustedOrigins matrisi + her ortam için test curl komutları.

---

## Sonraki Ders

→ [Ders 5.2.8 — Proxy arkasında çalışma — `X-Forwarded-*`](05-02-08-proxy-arkasinda-calisma-x-forwarded.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
