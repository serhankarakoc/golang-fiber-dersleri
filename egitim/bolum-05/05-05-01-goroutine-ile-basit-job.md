# Ders 5.5.1 — Goroutine ile basit job

🔴 **Seviye:** İleri  
**Süre:** ~35 dk  
**Ön koşul:** Modül 5.4; 1.6

---

## 1. Bu Nedir?

HTTP handler içinde ağır işi **goroutine** ile arka plana atmak basit job pattern'idir. Handler hemen 202 Accepted döner; işlem async devam eder.

E-posta gönderme, thumbnail üretme, webhook retry gibi "fire-and-forget" senaryolar — dikkatli kullanılmalı.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kullanıcı bekletmemek:

- Uzun PDF render HTTP timeout aşar
- Basit prototip için queue'suz başlangıç
- Worker pool (5.5.2) öncesi adım

---

## 3. Nasıl Yapılır?

```go
app.Post("/reports", func(c fiber.Ctx) error {
    var req struct {
        Email string `json:"email"`
        Range string `json:"range"`
    }
    if err := c.Bind().Body(&req); err != nil {
        return err
    }

    jobID := uuid.NewString()
    go func(email, rng, id string) {
        defer func() {
            if r := recover(); r != nil {
                slog.Error("job panic", slog.Any("recover", r), slog.String("job_id", id))
            }
        }()
        slog.Info("job start", slog.String("job_id", id))
        time.Sleep(5 * time.Second) // simüle ağır iş
        slog.Info("job done", slog.String("job_id", id), slog.String("email", email))
    }(req.Email, req.Range, jobID)

    return c.Status(fiber.StatusAccepted).JSON(fiber.Map{
        "job_id": jobID,
        "status": "queued",
    })
})
```

| Risk | Azaltma |
|------|---------|
| Sınırsız goroutine | Worker pool |
| Panic crash | defer recover |
| Durum takibi yok | job_id + store |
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
mkdir alistirmalar/ders-5-5-1 -Force
cd alistirmalar/ders-5-5-1
go mod init ders-5-5-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Goroutine ile basit job** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Sınırsız go func() trafikte | Buffered queue + pool |
| Context/Trace kopuk | job_id ile log correlation |
| Handler'dan local değişken capture hatası | Parametre olarak geçir |
| Shutdown'da job yarım | WaitGroup veya drain (5.5.3) |

---

## 6. Mini Quiz

**S1:** Neden 202 Accepted?

**S2:** go func param neden?

**S3:** defer recover neden?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** İş kabul edildi, henüz tamamlanmadı
**C2:** Closure capture bug önleme
**C3:** Job panic sunucuyu düşürmesin

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

job_id dönen async report endpoint + slog; panic simülasyon testi.

---

## Sonraki Ders

→ [Ders 5.5.2 — Worker pool pattern](05-05-02-worker-pool-pattern.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
