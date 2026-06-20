# Ders 5.4.5 — Bildirim sistemi örneği

🔴 **Seviye:** İleri  
**Süre:** ~50 dk  
**Ön koşul:** Ders 5.4.4

---

## 1. Bu Nedir?

**Bildirim sistemi**, olay tetikleyiciler (sipariş hazır, mesaj geldi) ile istemciye anlık iletimi birleştirir. SSE (feed) veya WebSocket (kişisel push) + REST (geçmiş) hibrit mimari yaygındır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Ürün ihtiyacı:

- Mobil/web push benzeri UX
- Okunmamış sayacı
- Offline kullanıcıya queue (5.5.5)

---

## 3. Nasıl Yapılır?

### Mimari

```
POST /orders → iş kuralı → notification bus → SSE/WS → istemci
GET  /notifications → REST geçmiş
GET  /notifications/stream → SSE canlı
```

```go
type Notification struct {
    ID      string    `json:"id"`
    UserID  string    `json:"user_id"`
    Title   string    `json:"title"`
    Read    bool      `json:"read"`
    Created time.Time `json:"created"`
}

var subscribers = sync.Map{} // userID -> chan Notification

app.Post("/notify/:userID", func(c fiber.Ctx) error {
    n := Notification{
        ID: uuid.NewString(), UserID: c.Params("userID"),
        Title: "Siparişiniz yola çıktı", Created: time.Now(),
    }
    if ch, ok := subscribers.Load(n.UserID); ok {
        select {
        case ch.(chan Notification) <- n:
        default:
        }
    }
    return c.JSON(n)
})

app.Get("/notifications/stream/:userID", func(c fiber.Ctx) error {
    uid := c.Params("userID")
    ch := make(chan Notification, 8)
    subscribers.Store(uid, ch)
    defer subscribers.Delete(uid)
    // SSE writer — ch'den oku, data: JSON\n\n yaz
    return nil // stream impl.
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
mkdir alistirmalar/ders-5-4-5 -Force
cd alistirmalar/ders-5-4-5
go mod init ders-5-4-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Bildirim sistemi örneği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Global broadcast — user filter yok | userID bazlı channel |
| Subscriber leak disconnect'te | defer subscribers.Delete |
| Blocking send | select default veya buffer |
| Bildirim kalıcılığı yok | DB + queue (5.5 modülü) |

---

## 6. Mini Quiz

**S1:** SSE vs WS bildirim?

**S2:** Subscriber map key?

**S3:** Offline kullanıcı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** SSE feed; WS kişisel duplex
**C2:** userID
**C3:** Queue/DB — stream kaçırır

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

REST geçmiş + SSE canlı minimal bildirim servisi; user izolasyon testi dokümante et.

---

## Sonraki Ders

→ [Ders 5.5.1 — Goroutine ile basit job](05-05-01-goroutine-ile-basit-job.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
