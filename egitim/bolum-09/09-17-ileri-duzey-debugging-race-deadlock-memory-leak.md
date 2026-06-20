# Ders 9.17 — İleri Düzey Debugging (Race, Deadlock, Memory Leak)

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Bölüm 5–6

---

## 1. Bu Nedir?

Üretimde görülen üç sinsi hata sınıfı:

| Problem | Belirti | Go aracı |
|---------|---------|----------|
| **Race condition** | Aralıklı yanlış sonuç | `-race` detector |
| **Deadlock** | Goroutine'ler kilitli | `pprof goroutine` |
| **Memory leak** | RAM sürekli artar | `pprof heap` |
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- TaskFlow SSE: uzun bağlantılar + goroutine leak riski
- Event bus: concurrent map erişimi race
- 8.14 email worker: channel deadlock potansiyeli

---

## 3. Nasıl Yapılır?

### Race condition

```go
// HATALI — 8.13 event bus
func (b *Bus) Subscribe(wsID string) chan Event {
    ch := make(chan Event, 16)
    b.clients[wsID][ch] = struct{}{} // map concurrent write — RACE
    return ch
}

// DOĞRU
func (b *Bus) Subscribe(wsID string) chan Event {
    b.mu.Lock()
    defer b.mu.Unlock()
    ch := make(chan Event, 16)
    // ...
    return ch
}
```

```powershell
go test -race ./...
```

### Deadlock

```go
// HATALI
ch := make(chan EmailJob) // unbuffered
ch <- job // blok — consumer yoksa deadlock

// DOĞRU
ch := make(chan EmailJob, 100)
```

Debug:

```powershell
curl http://localhost:3000/debug/pprof/goroutine?debug=2
# veya SIGQUIT: kill -SIGQUIT <pid>
```

### Memory leak — SSE

```go
// HATALI — unsubscribe yok, channel kapanmıyor
func Stream(c fiber.Ctx) error {
    ch := bus.Subscribe(wsID)
    for { /* ... */ } // client disconnect'te ch leak
}

// DOĞRU
defer bus.Unsubscribe(wsID, ch)
```

Heap profil:

```powershell
go tool pprof -http=:8080 http://localhost:3000/debug/pprof/heap
```

### Goroutine leak tespiti

```go
// test helper
func TestNoGoroutineLeak(t *testing.T) {
    before := runtime.NumGoroutine()
    runTestScenario()
    time.Sleep(100 * time.Millisecond)
    after := runtime.NumGoroutine()
    if after > before+2 {
        t.Fatalf("goroutine leak: before=%d after=%d", before, after)
    }
}
```

### Delve debugger

```powershell
go install github.com/go-delve/delve/cmd/dlv@latest
dlv debug ./cmd/api
# break internal/service/task_service.go:45
# continue
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-17 -Force
cd alistirmalar/ders-9-17
go mod init ders-9-17
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **İleri Düzey Debugging (Race, Deadlock, Memory Leak)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Prod'da `-race` | 5–10x yavaş; sadece test/staging |
| Mutex unutma | `sync.RWMutex` veya channel |
| Unbuffered channel + sync | Buffer veya select + timeout |
| pprof prod'da açık unutma | Auth veya sadece staging |
| Leak'i GC'ye bağlama | Goroutine/channel kapat |

---

## 6. Mini Quiz

**S1:** Race detector ne zaman çalışır?

**S2:** SSE'de en yaygın leak nedeni?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `go test -race` veya `go run -race` ile.

**C2:** Client disconnect'te subscribe channel/goroutine temizlenmemesi.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

TaskFlow event bus'a mutex ekle + race test + goroutine leak testi SSE için.

---

## Sonraki Ders

→ [Ders 9.18 — Go runtime tuning (GC, GOGC, GOMEMLIMIT)](09-18-go-runtime-tuning-gc-gogc-gomemlimit.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
