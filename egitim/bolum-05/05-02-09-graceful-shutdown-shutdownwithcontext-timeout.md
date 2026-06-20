# Ders 5.2.9 — Graceful shutdown — `ShutdownWithContext`, timeout

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.2.8; 4.1.3

---

## 1. Bu Nedir?

**Graceful shutdown**, yeni istek kabul etmeyi durdurup mevcut isteklerin tamamlanmasını bekleyerek sunucuyu kapatmaktır. Fiber v3 `app.ShutdownWithContext(ctx)` ile context timeout sınırı konur.

SIGTERM (Kubernetes pod eviction) senaryosunda veri kaybını azaltır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Ani kill (`SIGKILL`):

- Yarım kalan DB transaction
- WebSocket/SSE bağlantı kopması
- Load balancer hala ölü pod'a trafik yönlendirir

---

## 3. Nasıl Yapılır?

```go
package main

import (
    "context"
    "log"
    "os"
    "os/signal"
    "syscall"
    "time"

    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/slow", func(c fiber.Ctx) error {
        time.Sleep(3 * time.Second)
        return c.SendString("done")
    })

    go func() {
        if err := app.Listen(":3000"); err != nil {
            log.Printf("listen: %v", err)
        }
    }()

    quit := make(chan os.Signal, 1)
    signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
    <-quit

    log.Println("shutdown başlıyor...")
    ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
    defer cancel()

    if err := app.ShutdownWithContext(ctx); err != nil {
        log.Fatalf("shutdown hatası: %v", err)
    }
    log.Println("temiz çıkış")
}
```

### Kubernetes preStop

```yaml
lifecycle:
  preStop:
    exec:
      command: ["sleep", "5"]
```

| Parametre | Öneri |
|-----------|-------|
| Shutdown timeout | En uzun istek + buffer |
| preStop sleep | LB deregistration süresi |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-9 -Force
cd alistirmalar/ders-5-2-9
go mod init ders-5-2-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`ShutdownWithContext`, timeout** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ShutdownWithContext timeout yok | context.WithTimeout kullan |
| Background job graceful değil | OnShutdown hook ile durdur |
| LB hemen trafik kesmiyor | preStop + readiness |
| Shutdown sonrası log.Fatal Listen | Listen hatasını shutdown ile ayır |

---

## 6. Mini Quiz

**S1:** ShutdownWithContext ne bekler?

**S2:** Timeout aşılırsa?

**S3:** SIGTERM ne zaman?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Mevcut isteklerin bitmesi
**C2:** context.DeadlineExceeded — zorla kapanış
**C3:** K8s pod termination

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Graceful shutdown + 5s slow handler demo; timeout 3s vs 10s davranış raporu.

---

## Sonraki Ders

→ [Ders 5.2.10 — SendEarlyHints (HTTP 103)](05-02-10-sendearlyhints-http-103.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
