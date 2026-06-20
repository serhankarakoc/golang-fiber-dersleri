# Ders 5.5.2 — Worker pool pattern

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.5.1

---

## 1. Bu Nedir?

**Worker pool**, sabit sayıda goroutine'in paylaşımlı job kanalından iş almasıdır. Sınırsız `go func()` yerine backpressure ve kaynak üst sınırı sağlar.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

10.000 eşzamanlı istek = 10.000 goroutine riski. Pool:

- Worker sayısı = CPU * katsayı
- Buffered channel queue derinliği
- Reject veya 503 when full

---

## 3. Nasıl Yapılır?

```go
type Job struct {
    ID   string
    Work func() error
}

func StartPool(workers int, queueSize int) (chan<- Job, func()) {
    jobs := make(chan Job, queueSize)
    var wg sync.WaitGroup

    for i := 0; i < workers; i++ {
        wg.Add(1)
        go func(workerID int) {
            defer wg.Done()
            for job := range jobs {
                if err := job.Work(); err != nil {
                    slog.Error("job fail", slog.String("id", job.ID), slog.Any("err", err))
                }
            }
        }(i)
    }

    shutdown := func() {
        close(jobs)
        wg.Wait()
    }
    return jobs, shutdown
}

// main
jobs, shutdownPool := StartPool(4, 100)
defer shutdownPool()

app.Post("/tasks", func(c fiber.Ctx) error {
    id := uuid.NewString()
    select {
    case jobs <- Job{ID: id, Work: func() error { /* ... */ return nil }}:
        return c.JSON(fiber.Map{"job_id": id})
    default:
        return fiber.NewError(fiber.StatusServiceUnavailable, "queue full")
    }
})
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
mkdir alistirmalar/ders-5-5-2 -Force
cd alistirmalar/ders-5-5-2
go mod init ders-5-5-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Worker pool pattern** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Unbuffered channel deadlock | Buffer veya select default |
| close(jobs) unutma shutdown'da | Worker'lar range'den çıksın |
| Work closure capture loop bug | Job struct'a değer kopyala |
| Worker sayısı = GOMAXPROCS*10 körü | Benchmark ile ayarla |

---

## 6. Mini Quiz

**S1:** Worker pool ne sınırlar?

**S2:** Queue full ne dönmeli?

**S3:** close(jobs) etkisi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Eşzamanlı job goroutine sayısı
**C2:** 503 veya retry-after
**C3:** Worker loop sonlanır

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

4 worker, 50 buffer pool + metrics (queue depth gauge); load test notu.

---

## Sonraki Ders

→ [Ders 5.5.3 — `context` ile job iptali](05-05-03-context-ile-job-iptali.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
