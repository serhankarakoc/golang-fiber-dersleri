# Ders 9.15 — Güvenlik Denetimi (Security Audit Checklist)

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Bölüm 3 + 8

---

## 1. Bu Nedir?

**Security audit**, uygulamayı bilinen zafiyet kalıplarına karşı sistematik kontroldür. OWASP API Security Top 10 temel alınır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- TaskFlow: auth, RBAC, dosya upload, SSE — her biri saldırı yüzeyi
- Compliance (KVKK/GDPR) veri koruma gerektirir
- Prod öncesi zorunlu kapı

---

## 3. Nasıl Yapılır?

### OWASP API Top 10 — TaskFlow mapping

| # | Risk | TaskFlow kontrol |
|---|------|------------------|
| API1 | Broken Object Level Auth | workspace_id filtresi her sorguda |
| API2 | Broken Auth | JWT secret, refresh rotation |
| API3 | Excessive Data Exposure | Response'ta password_hash yok |
| API4 | Rate limiting yok | limiter middleware |
| API5 | Broken Function Level Auth | RBAC middleware |
| API6 | Mass assignment | Bind struct, fazla alan ignore |
| API7 | SSRF | Webhook URL validate (plugin) |
| API8 | Injection | Parametreli SQL |
| API9 | Improper assets | .env git'te yok |
| API10 | Logging insufficient | Audit log |

### Checklist (kopyala-yapıştır)

```markdown
## Kimlik Doğrulama
- [ ] JWT secret ≥ 32 karakter prod'da
- [ ] Refresh token hash'li saklanıyor
- [ ] Login rate limit aktif
- [ ] Token expiration uygun (access 15m)

## Yetkilendirme
- [ ] Her endpoint RBAC kontrolü
- [ ] Cross-tenant erişim testi geçiyor
- [ ] Admin-only endpoint'ler korunuyor

## Veri
- [ ] SQL parametreli sorgu
- [ ] Password bcrypt
- [ ] PII loglanmıyor
- [ ] HTTPS prod'da zorunlu

## Upload
- [ ] MIME whitelist
- [ ] Max boyut limiti
- [ ] Dosya public değil (presigned)

## HTTP
- [ ] CORS spesifik origin
- [ ] Security headers (HSTS, X-Content-Type)
- [ ] CSRF (cookie auth varsa)

## Bağımlılık
- [ ] go mod vulnerability scan (govulncheck)
- [ ] Docker image scan (trivy)
```

### Otomatik araçlar

```powershell
go install golang.org/x/vuln/cmd/govulncheck@latest
govulncheck ./...

docker run aquasec/trivy image taskflow:latest
```

### Security headers middleware

```go
app.Use(func(c fiber.Ctx) error {
    c.Set("X-Content-Type-Options", "nosniff")
    c.Set("X-Frame-Options", "DENY")
    c.Set("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return c.Next()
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
mkdir alistirmalar/ders-9-15 -Force
cd alistirmalar/ders-9-15
go mod init ders-9-15
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Güvenlik Denetimi (Security Audit Checklist)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sadece penetration test | Sürekli checklist + otomasyon |
| Security son sprint | Her PR'de temel kontrol |
| Dependency scan yok | CI'da govulncheck |
| Audit log'da şifre | Metadata sanitize |
| "Güvenli hissediyorum" | Kanıt: test + scan raporu |

---

## 6. Mini Quiz

**S1:** IDOR nedir? TaskFlow örneği?

**S2:** govulncheck ne yapar?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Insecure Direct Object Reference; başka workspace'in task'ına erişim.

**C2:** Go modül bağımlılıklarında bilinen CVE tarar.

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Tamamlanmış security audit checklist + govulncheck raporu + 1 IDOR testi.

---

## Sonraki Ders

→ [Ders 9.16 — Kapasite planlama (capacity planning)](09-16-kapasite-planlama-capacity-planning.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
