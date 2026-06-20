# Ders 6.2 — Test Timeout ve `-race` Bayrağı

🟡 **Seviye:** Orta  
**Süre:** ~20 dakika  
**Ön koşul:** Ders 6.1

---

## 1. Bu Nedir?

Go testlerinde iki kritik güvenlik ağı vardır:

**Test timeout** — Tek bir test veya tüm paket belirli süreyi aşarsa Go testi öldürür.  
**Race detector (`-race`)** — Eşzamanlı kodda veri yarışını (data race) çalışma anında tespit eder.

```
Veri yarışı = İki goroutine aynı bellek adresine
              en az biri yazıyor,
              senkronizasyon yok
```

Fiber uygulamalarında goroutine, middleware ve cache kullanımı yaygındır; race detector bu hataları production'a gitmeden yakalar.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

| Senaryo | Race olmadan | Race ile |
|---------|--------------|----------|
| Paylaşımlı sayaç | Bazen doğru sonuç | `% race detected` |
| Global map'e eşzamanlı yazma | Panik veya sessiz bozulma | Satır numarasıyla rapor |
| Cache middleware | Nadiren görülen bug | CI'da yakalanır |

Timeout olmadan asılı kalan integration testi tüm CI pipeline'ını bloke eder. `-race` olmadan concurrency bug'ları production'da patlar.

---

## 3. Nasıl Yapılır?

### Tek test timeout — `t.SetDeadline`

Go 1.20+ ile her test kendi deadline'ına sahip olabilir:

```go
func TestWithDeadline(t *testing.T) {
    if deadline, ok := t.Deadline(); ok {
        t.Logf("test bitiş: %v", deadline)
    }
    ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
    defer cancel()

    // context-aware işlem
    select {
    case <-doWork():
        // OK
    case <-ctx.Done():
        t.Fatal("işlem 2 saniyede bitmedi")
    }
}
```

### Paket geneli timeout

```powershell
go test ./internal/service/... -timeout 30s -v
```

Varsayılan paket timeout'u **10 dakikadır**; integration testlerde açıkça belirtmek iyi pratiktir.

### Race detector

```powershell
go test ./... -race -count=1
```

Race tespit edildiğinde örnek çıktı:

```
WARNING: DATA RACE
Write at 0x00c0001a8040 by goroutine 8:
  myapp/internal/cache.(*Store).Set()
      cache.go:42

Previous read at 0x00c0001a8040 by goroutine 12:
  myapp/internal/cache.(*Store).Get()
      cache.go:35
```

### Fiber handler'da race örneği ve düzeltme

**Hatalı — korumasız map:**

```go
var hits = make(map[string]int)

func HitCounter() fiber.Handler {
    return func(c fiber.Ctx) error {
        hits[c.Path()]++ // DATA RACE!
        return c.Next()
    }
}
```

**Doğru — `sync.RWMutex` veya `sync.Map`:**

```go
type HitStore struct {
    mu   sync.RWMutex
    data map[string]int
}

func (s *HitStore) Inc(key string) {
    s.mu.Lock()
    defer s.mu.Unlock()
    s.data[key]++
}
```

### CI'da race + timeout birlikte

```powershell
go test ./... -race -timeout 5m -count=1 -shuffle=on
```

`-shuffle=on` test sırasını karıştırır; sıraya bağlı gizli bug'ları ortaya çıkarır.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Korumasız global değişkenli bir middleware yaz; `-race` ile fail al.
2. `sync.Mutex` ekleyerek testi geçir.
3. `time.Sleep(10*time.Second)` içeren testte `-timeout 2s` ile öldürüldüğünü gör.
4. `notlarim/6.2.md` dosyasına race raporunun ekran görüntüsünü/notunu ekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Sadece `-race`'i release build'de çalıştırmak | CI'da her PR'da `-race` zorunlu kıl |
| Race testini `-short` ile atlamak | Integration hariç her pakette race koş |
| `-race` ile benchmark birlikte | Benchmark ayrı job; race 2–10x yavaşlatır |
| Timeout'u çok kısa tutmak | Flaky test; gerçekçi süre + retry stratejisi |
| `t.Parallel()` + paylaşımlı state | Her parallel test kendi fixture'ını kullansın |

---

## 6. Mini Quiz

**S1:** `-race` bayrağı ne tespit eder?  
**S2:** Varsayılan `go test` paket timeout'u kaç saniyedir?  
**S3:** Race detector performansı nasıl etkiler?  
**S4:** `t.Helper()` ne işe yarar?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Eşzamanlı erişimde senkronizasyon olmadan okuma/yazma (data race).  
**C2:** 10 dakika (600 saniye).  
**C3:** Testleri yaklaşık 2–10 kat yavaşlatır; sadece CI/dev'de kullanılır.  
**C4:** Hata satırını yardımcı fonksiyon yerine çağıran test satırında gösterir.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** Basit bir in-memory rate limiter middleware yaz (`map[string]int` + goroutine). Önce race testi fail etsin, sonra mutex ile düzelt. Makefile'a `test-race` hedefi ekle:

```makefile
test-race:
	go test ./... -race -timeout 5m -count=1
```

---

## Sonraki Ders

→ [Ders 6.3 — Handler birim testi — örneklerle](06-03-handler-birim-testi-orneklerle.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
