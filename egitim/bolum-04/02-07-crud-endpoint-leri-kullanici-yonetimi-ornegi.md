# Ders 4.2.7 — CRUD endpoint'leri — kullanıcı yönetimi örneği

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 4.2.6

---

## 1. Bu Nedir?

**CRUD** — Create, Read, Update, Delete. TaskFlow kullanıcı yönetimi tam REST CRUD örneğidir.

| Method | Path | İşlem |
|--------|------|-------|
| POST | /v1/users | Kayıt |
| GET | /v1/users | Liste |
| GET | /v1/users/:id | Detay |
| PUT | /v1/users/:id | Tam güncelleme |
| PATCH | /v1/users/:id | Kısmi güncelleme |
| DELETE | /v1/users/:id | Sil |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kullanıcı yönetimi auth modülünün temelidir. CRUD'u doğru kurmak JWT, RBAC derslerinin ön koşuludur.

---

## 3. Nasıl Yapılır?

```go
// internal/handler/user_handler.go
type UserHandler struct { svc *service.UserService }

func (h *UserHandler) Create(c fiber.Ctx) error {
    var req service.CreateUserInput
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Create(c.Context(), req)
    if err != nil {
        return mapUserError(err)
    }
    return c.Status(fiber.StatusCreated).JSON(response.OK(user))
}

func (h *UserHandler) Update(c fiber.Ctx) error {
    id, _ := c.ParamsInt("id")
    var req service.UpdateUserInput
    if err := c.Bind().Body(&req); err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "geçersiz JSON")
    }
    user, err := h.svc.Update(c.Context(), int64(id), req)
    if err != nil {
        return mapUserError(err)
    }
    return c.JSON(response.OK(user))
}
```

Repository:
```go
func (r *PostgresUserRepo) Insert(ctx context.Context, u *User) error {
    return r.pool.QueryRow(ctx,
        `INSERT INTO users (email, name, password_hash) VALUES ($1,$2,$3) RETURNING id`,
        u.Email, u.Name, u.PasswordHash).Scan(&u.ID)
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-7 -Force
cd alistirmalar/ders-4-2-7
go mod init ders-4-2-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **kullanıcı yönetimi örneği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| password_hash'i JSON'da dönmek | Password alanını json:"-" ile gizle |
| PUT'ta tüm alan zorunlu | PATCH ile kısmi güncelleme sun |
| Silinen kullanıcıyı hard delete | Soft delete düşün (4.3.11) |
| Email unique kontrolü yok | 409 Conflict döndür |

---

## 6. Mini Quiz

**S1:** PUT vs PATCH?

**S2:** Create hangi status?

**S3:** Password response'da olmalı mı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** PUT tam kaynak; PATCH kısmi alan güncelleme
**C2:** 201 Created
**C3:** Hayır, asla

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

User CRUD'un tamamını yaz; integration test ile POST→GET→PATCH→DELETE akışını doğrula.

---

## Sonraki Ders

→ [Ders 4.2.8 — ErrorHandler](02-08-errorhandler-merkezi-hata-yonetimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
