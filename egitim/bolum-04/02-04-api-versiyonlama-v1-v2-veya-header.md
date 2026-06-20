# Ders 4.2.4 — API versiyonlama: /v1/, /v2/ veya header

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.2.3

---

## 1. Bu Nedir?

API değiştiğinde eski istemciler kırılmamalı. **Versiyonlama** bunu sağlar.

Yaygın yöntemler:
1. **URL prefix:** `/v1/tasks`, `/v2/tasks` (TaskFlow tercihi)
2. **Header:** `Accept: application/vnd.taskflow.v2+json`
3. **Query:** `?version=2` (daha az tercih edilir)
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Task response'a zorunlu alan eklediğinde v1 istemcileri etkilenmemeli. v2'de yeni şema, v1 deprecated ama çalışır kalmalı.

---

## 3. Nasıl Yapılır?

```go
// internal/router/router.go
func Setup(app *fiber.App, deps *Deps) {
    v1 := app.Group("/v1")
    registerV1(v1, deps)

    v2 := app.Group("/v2")
    registerV2(v2, deps)
}

func registerV1(r fiber.Router, deps *Deps) {
    r.Get("/tasks/:id", deps.TaskV1.GetByID)
}

func registerV2(r fiber.Router, deps *Deps) {
    r.Get("/tasks/:id", deps.TaskV2.GetByID) // assignee alanı eklendi
}
```

Deprecation header:
```go
c.Set("Deprecation", "true")
c.Set("Sunset", "2026-12-31")
c.Set("Link", "</v2/tasks>; rel="successor-version"")
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-4 -Force
cd alistirmalar/ders-4-2-4
go mod init ders-4-2-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **API versiyonlama: /v1/, /v2/ veya header** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Breaking change'i v1'e eklemek | Yeni davranış v2'de |
| Versiyonsuz public API | En baştan /v1/ kullan |
| Çok fazla aktif versiyon | 2-3 versiyon yeter; eskiyi sunset et |
| Versiyonu sadece dokümante etmek | URL veya header ile zorunlu kıl |

---

## 6. Mini Quiz

**S1:** URL versiyonlama avantajı?

**S2:** Sunset header ne?

**S3:** TaskFlow neden /v1/ kullanır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Basit, cache ve routing kolay
**C2:** Versiyonun kaldırılacağı tarih
**C3:** Açık, test edilebilir, standart

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

v2 task listesine `assignee_name` alanı ekle; v1 aynı kalsın. CHANGELOG.md'ye breaking/non-breaking ayrımı yaz.

---

## Sonraki Ders

→ [Ders 4.2.5 — Sayfalama](02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
