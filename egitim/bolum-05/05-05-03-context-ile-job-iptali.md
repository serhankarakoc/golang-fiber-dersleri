# Ders 5.5.3 — `context` ile job iptali

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.5.2; 1.6.5

---

## 1. Bu Nedir?

**context.Context**, job'lara deadline, iptal sinyali ve değer taşır. `ctx.Done()` ile uzun işlem kesilir; graceful shutdown'da bekleyen job'lar iptal edilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Shutdown ve timeout:

- Kullanıcı isteği iptal → arka plan iş gereksiz devam etmesin
- 30 dk rapor job'u 5 dk timeout
- Parent trace context job'a propagate

---

## 3. Nasıl Yapılır?

```go
app.Post("/export", func(c fiber.Ctx) error {
    ctx, cancel := context.WithTimeout(c.Context(), 2*time.Minute)
    // NOT: handler return edince cancel — job kendi ctx almalı
    jobCtx, jobCancel := context.WithTimeout(context.Background(), 2*time.Minute)

    jobID := uuid.NewString()
    go func() {
        defer jobCancel()
        if err := runExport(jobCtx, jobID); err != nil {
            if errors.Is(err, context.Canceled) {
                slog.Info("job canceled", slog.String("id", jobID))
                return
            }
            slog.Error("job error", slog.Any("err", err))
        }
    }()
    _ = ctx
    _ = cancel
    return c.JSON(fiber.Map{"job_id": jobID})
})

func runExport(ctx context.Context, id string) error {
    for step := 0; step < 100; step++ {
        select {
        case <-ctx.Done():
            return ctx.Err()
        default:
            time.Sleep(100 * time.Millisecond)
        }
    }
    return nil
}
```

### Shutdown entegrasyonu

```go
shutdownCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()
_ = app.ShutdownWithContext(shutdownCtx)
jobCancelAll() // global job registry
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-5-3 -Force
cd alistirmalar/ders-5-5-3
go mod init ders-5-5-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`context` ile job iptali** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Handler ctx job'a aynen | Handler bitince cancel olabilir — ayrı ctx |
| ctx.Done() kontrol yok loop'ta | select ile periyodik kontrol |
| jobCancel unutma | defer jobCancel goroutine içinde |
| Cancel reason loglanmıyor | ctx.Err() ile ayır |

---

## 6. Mini Quiz

**S1:** context.WithTimeout ne?

**S2:** ctx.Done() ne döner?

**S3:** Shutdown'da job?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Süre dolunca otomatik cancel
**C2:** Cancel/deadline channel
**C3:** Cancel + WaitGroup drain

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Cancel edilebilir export job + shutdown demo; iptal log örneği.

---

## Sonraki Ders

→ [Ders 5.5.4 — Cron job: `robfig/cron`](05-05-04-cron-job-robfig-cron.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
