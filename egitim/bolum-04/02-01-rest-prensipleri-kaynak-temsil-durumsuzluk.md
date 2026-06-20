# Ders 4.2.1 — REST prensipleri — kaynak, temsil, durumsuzluk

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.1.10

---

## 1. Bu Nedir?

**REST**, HTTP üzerinden kaynaklara (resource) erişim stilidir.

- **Kaynak:** tasks, users, projects (TaskFlow varlıkları)
- **Temsil:** JSON gövdesi
- **Durumsuzluk:** Sunucu istemci oturumu tutmaz; her istek JWT veya API key taşır

```
GET    /v1/tasks/42   → tasks kaynağının 42 numaralı temsili
POST   /v1/tasks      → yeni task oluştur
PUT    /v1/tasks/42   → tam güncelleme
PATCH  /v1/tasks/42   → kısmi güncelleme
DELETE /v1/tasks/42   → sil
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tutarsız endpoint isimlendirmesi (`/getTask`, `/createTask`) API tüketicisini zorlar. REST kaynak odaklı URL'ler ve HTTP fiilleri ile öngörülebilir API üretir.

---

## 3. Nasıl Yapılır?

TaskFlow REST route'ları:

```go
v1 := app.Group("/v1")
tasks := v1.Group("/tasks")
tasks.Get("/", taskH.List)
tasks.Post("/", taskH.Create)
tasks.Get("/:id", taskH.GetByID)
tasks.Put("/:id", taskH.Update)
tasks.Delete("/:id", taskH.Delete)

users := v1.Group("/users")
users.Get("/", userH.List)
users.Post("/", userH.Register)
```

İsimlendirme kuralları:
- Çoğul isim: `/tasks` ✓, `/task` ✗
- Fiil URL'de yok: `/tasks/42/complete` yerine `PATCH /tasks/42` + `{"status":"done"}`
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-1 -Force
cd alistirmalar/ders-4-2-1
go mod init ders-4-2-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **kaynak, temsil, durumsuzluk** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| URL'de fiil kullanmak | HTTP method fiili taşır; path kaynak olmalı |
| Tekil kaynak adı | Çoğul kullan: /tasks |
| Durum bilgisini sadece sunucuda tutmak | JWT/API key ile istemci kimliği taşı |
| Her işlem için POST | GET okuma, DELETE silme için uygun method seç |

---

## 6. Mini Quiz

**S1:** REST'te kaynak nedir?

**S2:** Durumsuzluk ne demek?

**S3:** POST /v1/tasks ne yapar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** URL ile tanımlanan domain varlığı (task, user)
**C2:** Sunucu istemci oturumu saklamaz
**C3:** Yeni task kaynağı oluşturur

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

TaskFlow `projects` kaynağı için REST tablosu ve 5 route tanımla; henüz handler yazmadan API sözleşmesi dokümanı oluştur.

---

## Sonraki Ders

→ [Ders 4.2.2 — HTTP durum kodları](02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
