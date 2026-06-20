# Ders 4.2.14 — API dokümantasyonu — Swagger/OpenAPI

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.2.13

---

## 1. Bu Nedir?

**OpenAPI (Swagger)**, REST API'nin makine ve insan okunabilir spesifikasyonudur.

TaskFlow endpoint'leri, request/response şemaları ve auth gereksinimleri tek YAML/JSON dosyasında tanımlanır; Swagger UI ile tarayıcıda test edilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Dokümantasyon kod ile senkron kalmazsa güvenilmez olur. swaggo/swag ile Go comment'lerinden spec üretmek popülerdir.

---

## 3. Nasıl Yapılır?

```go
// @title TaskFlow API
// @version 1.0
// @host localhost:3000
// @BasePath /v1

// CreateTask godoc
// @Summary      Görev oluştur
// @Tags         tasks
// @Accept       json
// @Produce      json
// @Param        body  body  CreateTaskRequest  true  "Görev"
// @Success      201   {object}  response.Envelope
// @Failure      422   {object}  response.Envelope
// @Router       /tasks [post]
func (h *TaskHandler) Create(c fiber.Ctx) error { /* ... */ }
```

```bash
go install github.com/swaggo/swag/cmd/swag@latest
swag init -g cmd/api/main.go -o docs
```

Fiber'da swagger UI:
```go
import swagger "github.com/gofiber/swagger/v2"
app.Get("/swagger/*", swagger.HandlerDefault)
app.Static("/swagger", "./docs")
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-14 -Force
cd alistirmalar/ders-4-2-14
go mod init ders-4-2-14
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Swagger/OpenAPI** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Swagger'ı manuel güncellemek | Comment veya codegen ile otomatik |
| Auth header dokümante etmemek | @Security Bearer |
| Production'da swagger açık | Dev/staging'de aç; prod'da kapat |
| Örnek response eksik | @Success ile şema belirt |

---

## 6. Mini Quiz

**S1:** OpenAPI ne sağlar?

**S2:** swag init ne üretir?

**S3:** Swagger UI faydası?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Standart API spesifikasyonu
**C2:** docs/swagger.json ve docs.go
**C3:** Tarayıcıdan canlı test

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

TaskFlow'un tüm v1 endpoint'lerini swag ile dokümante et; CI'da swag init drift kontrolü ekle.

---

## Sonraki Ders

→ [Ders 4.3.1 — SQL temelleri](03-01-sql-temelleri-select-insert-update-delete-join.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
