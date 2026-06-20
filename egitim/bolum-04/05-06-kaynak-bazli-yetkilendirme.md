# Ders 4.5.6 — Kaynak bazlı yetkilendirme

🔴 **Seviye:** İleri  
**Süre:** 35 dk  
**Ön koşul:** 4.5.5

---

## 1. Bu Nedir?

**Kaynak bazlı yetki:** Sadece rol değil, **kaynağın sahibi** kontrol edilir.

TaskFlow: user yalnızca `assignee_id = kendi id` veya `creator_id = kendi id` task'ı güncelleyebilir. Admin hepsini.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

RBAC alone yetmez: user A, user B'nin task'ını değiştirmemeli. Ownership service katmanında doğrulanır.

---

## 3. Nasıl Yapılır?

```go
func (s *TaskService) Update(ctx context.Context, actorID int64, role string, taskID int64, title string) (*Task, error) {
    task, err := s.repo.GetByID(ctx, taskID)
    if err != nil {
        return nil, err
    }
    if role != "admin" && task.AssigneeID != actorID && task.CreatorID != actorID {
        return nil, ErrForbidden
    }
    return s.repo.Update(ctx, taskID, title)
}

func (h *TaskHandler) Update(c fiber.Ctx) error {
    userID := c.Locals("user_id").(int64)
    role := c.Locals("role").(string)
    id, _ := c.ParamsInt("id")
    // bind req
    task, err := h.svc.Update(c.Context(), userID, role, int64(id), req.Title)
    if errors.Is(err, service.ErrForbidden) {
        return fiber.NewError(fiber.StatusForbidden, "bu göreve erişim yok")
    }
    return c.JSON(response.OK(task))
}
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
mkdir alistirmalar/ders-4-5-6 -Force
cd alistirmalar/ders-4-5-6
go mod init ders-4-5-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Kaynak bazlı yetkilendirme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Yetkiyi sadece handler'da | Service'te de doğrula (defense in depth) |
| IDOR açığı | Her kaynak erişiminde ownership check |
| Admin bypass unutmak | Role admin ise skip ownership |
| assignee null edge case | Creator veya public policy tanımla |

---

## 6. Mini Quiz

**S1:** IDOR ne?

**S2:** Ownership nerede kontrol?

**S3:** Admin bypass?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Insecure Direct Object Reference — başkasının kaynağına erişim
**C2:** Service katmanı (handler'a ek olarak)
**C3:** role==admin ise ownership atla

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Task delete için ownership + admin policy. Property-based test: random user/task kombinasyonları.

---

## Sonraki Ders

→ [Ders 4.5.7 — API key](05-07-api-key-yonetimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
