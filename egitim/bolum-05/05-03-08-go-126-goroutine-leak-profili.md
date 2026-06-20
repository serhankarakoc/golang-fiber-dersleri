# Ders 5.3.8 — Go 1.26 goroutine leak profili

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.3.7; 1.8.11

---

## 1. Bu Nedir?

**Goroutine leak**, bitmeyen veya bloklanmış goroutine'lerin zamanla birikmesidir. Go 1.26 ile pprof goroutine profili ve runtime trace iyileştirmeleri leak tespitini kolaylaştırır.

Fiber SSE/WebSocket/job handler'larında unutulan goroutine sık leak kaynağıdır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Leak belirtileri:

- Memory yavaş artış
- `runtime.NumGoroutine()` sürekli yükselir
- OOM kill — prod outage

---

## 3. Nasıl Yapılır?

### Leak simülasyonu (eğitim)

```go
var leakCh = make(chan struct{})

app.Get("/leak", func(c fiber.Ctx) error {
    go func() {
        <-leakCh // sonsuza blok — KASITLI anti-pattern
    }()
    return c.SendStatus(204)
})

app.Get("/debug/goroutines", func(c fiber.Ctx) error {
    return c.JSON(fiber.Map{
        "count": runtime.NumGoroutine(),
    })
})
```

### pprof goroutine profili

```bash
go tool pprof http://localhost:3000/debug/pprof/goroutine
# (pprof middleware 5.1.2 gerekli)
(pprof) top
(pprof) traces
```

### Go 1.26 trace

```bash
curl -o trace.out "http://localhost:6060/debug/pprof/trace?seconds=10"
go tool trace trace.out
```

| Araç | Soru |
|------|------|
| NumGoroutine | Anlık sayı trendi |
| pprof goroutine | Stack nerede bloklu |
| trace | Scheduler olayları |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-3-8 -Force
cd alistirmalar/ders-5-3-8
go mod init ders-5-3-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Go 1.26 goroutine leak profili** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Goroutine spawn without exit path | context.Done() dinle |
| Leak test kodu prod'da | Sadece dev profil |
| Sadece heap bakmak | Goroutine profili ayrı |
| Shutdown'da worker durmuyor | Graceful job cancel (5.5.3) |

---

## 6. Mini Quiz

**S1:** Goroutine leak belirtisi?

**S2:** pprof goroutine ne?

**S3:** SSE/WebSocket riski?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** NumGoroutine sürekli artış
**C2:** Bloklu goroutine stack'leri
**C3:** Uzun ömürlü conn goroutine'leri

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Kasıtlı leak + fix PR; önce/sonra goroutine count grafiği (metin tablo yeterli).

---

## Sonraki Ders

→ [Ders 5.4.1 — SSE (Server-Sent Events) — tek yönlü akış](05-04-01-sse-server-sent-events-tek-yonlu-akis.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
