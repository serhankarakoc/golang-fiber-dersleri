# Ders 8.23 — v2 → v3 Geçiş Senaryosu (Bonus)

🏆 **Seviye:** Uzman (Bonus)  
**Süre:** ~60 dakika  
**Ön koşul:** Bölüm 2 + Ders 8.3

---

## 1. Bu Nedir?

TaskFlow'u Fiber **v2**'den **v3**'e taşıma pratiği. v3'te handler imzası, context API ve middleware yapısı değişti.

Ana değişiklikler:

| Alan | Fiber v2 | Fiber v3 |
|------|----------|----------|
| Import | `fiber/v2` | `fiber/v3` |
| Handler | `func(c *fiber.Ctx) error` | `func(c fiber.Ctx) error` |
| Body parse | `c.BodyParser(&v)` | `c.Bind().Body(&v)` |
| JSON response | `c.JSON(v)` | `c.JSON(v)` (aynı) |
| Route param | `c.Params("id")` | `c.Params("id")` (aynı) |
| Grup middleware | `group.Use(fn)` | `group.Use(fn)` |

Detaylı tablo: [Ek B — Fiber v3 migration referansı](../../ekler/ek-b-fiber-v3-api-migration-referansi-v2-v3-tam-tablo.md)
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Mevcut Fiber v2 projeleri v3'e geçiyor
- TaskFlow zaten v3 ile yazıldı; bu ders **tersine mühendislik** pratiği
- Breaking change'leri sistematik yaklaşımla yönetmek
- Go 1.26.4 + v3 birlikte çalışma doğrulaması

---

## 3. Nasıl Yapılır?

### Adım 1 — Branch oluştur

```powershell
git checkout -b migrate/fiber-v3
```

### Adım 2 — go.mod güncelle

```diff
- github.com/gofiber/fiber/v2 v2.52.9
+ github.com/gofiber/fiber/v3 v3.0.0
```

```powershell
go mod tidy
```

### Adım 3 — Import toplu değiştir

```powershell
# PowerShell — dikkatli kullan, diff kontrol et
Get-ChildItem -Recurse -Filter *.go | ForEach-Object {
    (Get-Content $_.FullName) -replace 'fiber/v2', 'fiber/v3' | Set-Content $_.FullName
}
```

### Adım 4 — Handler imzası

```diff
- func (h *AuthHandler) Login(c *fiber.Ctx) error {
+ func (h *AuthHandler) Login(c fiber.Ctx) error {
```

v3'te `fiber.Ctx` interface; pointer değil.

### Adım 5 — Body binding

```diff
- if err := c.BodyParser(&in); err != nil {
+ if err := c.Bind().Body(&in); err != nil {
```

### Adım 6 — Query/Param binding

```diff
- limit := c.QueryInt("limit", 50)
+ limit := c.Query("limit", "50") // veya c.QueryInt v3 API'sine göre
```

v3'te `c.QueryInt` mevcut; dokümantasyonu kontrol et.

### Adım 7 — Middleware

```diff
- func Auth(secret []byte) fiber.Handler {
-     return func(c *fiber.Ctx) error {
+ func Auth(secret []byte) fiber.Handler {
+     return func(c fiber.Ctx) error {
```

### Adım 8 — Error handler

```diff
- func GlobalErrorHandler(c *fiber.Ctx, err error) error {
+ func GlobalErrorHandler(c fiber.Ctx, err error) error {
```

### Adım 9 — Test güncelle

```go
// httptest hâlâ çalışır
result, err := app.Test(req)
```

### Adım 10 — Derleme ve test

```powershell
go build ./...
go test ./... -count=1
go vet ./...
```

### Geçiş kontrol listesi

- [ ] Tüm `fiber/v2` import'ları `v3`
- [ ] `*fiber.Ctx` → `fiber.Ctx`
- [ ] `BodyParser` → `Bind().Body`
- [ ] `FormFile` API uyumu
- [ ] Middleware imzaları
- [ ] Third-party middleware v3 uyumlu mu (cors, limiter, pprof)
- [ ] SSE `Flush()` davranışı
- [ ] CI yeşil

### v2'de kalma stratejisi (geçici)

Büyük projede:

```
Phase 1: Yeni endpoint'ler v3 microservice
Phase 2: Eski monolith v2'de kalır
Phase 3: API gateway ile birleştir
```

TaskFlow küçük olduğu için **big bang** geçiş uygundur.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. TaskFlow'da bilerek bir handler'ı v2 imzasına çevir → derleme hatası gör.
2. Ek B tablosundan 10 madde seç; kodda karşılığını bul.
3. `swag` annotation'ları v3 ile uyumlu mu kontrol et.
4. SSE stream v3'te çalışıyor mu curl ile test.
5. `notlarim/8.23.md`: en zor 3 breaking change.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sadece import değiştirmek | Handler imza + Bind API |
| v2 middleware v3'te kullanmak | v3 uyumlu versiyon bul |
| `*fiber.Ctx` pointer alışkanlığı | Interface value receiver |
| Testleri güncellememek | `app.Test` ile smoke test |
| Production'da big bang | Önce staging; rollback planı |

---

## 6. Mini Quiz

**S1:** v3'te handler parametresi neden pointer değil?

**S2:** `BodyParser` yerine ne kullanılır?

**S3:** Geçişte ilk çalıştırılacak komut?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `fiber.Ctx` artık interface; implementasyon detayı gizli.

**C2:** `c.Bind().Body(&struct)`.

**C3:** `go mod tidy` sonra `go build ./...`.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`docs/migration-v2-v3.md` yaz: TaskFlow'da yaptığın (veya simüle ettiğin) değişikliklerin listesi + before/after kod örnekleri. Ek B ile çapraz referans.

Commit: `docs: Fiber v2 to v3 migration notes (bonus ders 8.23)`

---

## Capstone Tamamlandı

Tebrikler! TaskFlow API capstone'unu bitirdin. Kontrol listesi:

- [ ] Auth (JWT + refresh)
- [ ] RBAC (admin/member/viewer)
- [ ] Workspace + Task CRUD + durum makinesi
- [ ] Label, Comment, Attachment
- [ ] SSE + Email
- [ ] Rate limit, Cache, CORS
- [ ] Audit log
- [ ] OpenAPI docs
- [ ] Test + CI
- [ ] Docker Compose
- [ ] (Bonus) K8s + v2→v3

→ [Bölüm 9 — Uzmanlık ve Mimari](../bolum-09/09-01-monolith-vs-mikroservis-ne-zaman-hangisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
