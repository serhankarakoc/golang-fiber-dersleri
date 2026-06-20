# Ders 4.4.7 — TTL ve invalidation stratejileri

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.4.6

---

## 1. Bu Nedir?

**TTL** (Time To Live), cache key'in otomatik silinme süresidir. **Invalidation** veri değişince cache'i temizlemedir.

Stratejiler:
- **TTL-only:** Basit; stale riski TTL kadar
- **Write-through invalidation:** Update'te key sil
- **Tag/pattern invalidation:** `taskflow:list:*` toplu sil
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Sonsuz TTL stale data; sıfır TTL cache faydasız yok. Doğru denge iş kuralına bağlı.

---

## 3. Nasıl Yapılır?

```go
const (
    TaskDetailTTL = 5 * time.Minute
    TaskListTTL   = 30 * time.Second
)

func (s *TaskService) invalidateTask(ctx context.Context, id int64) {
    pipe := s.rdb.Pipeline()
    pipe.Del(ctx, fmt.Sprintf("taskflow:task:%d", id))
    pipe.Del(ctx, "taskflow:tasks:list:page:1") // basit invalidation
    _, _ = pipe.Exec(ctx)
}

// Pattern delete (dikkatli — production'da SCAN kullan)
func (s *TaskService) invalidateAllLists(ctx context.Context) {
    iter := s.rdb.Scan(ctx, 0, "taskflow:tasks:list:*", 100).Iterator()
    for iter.Next(ctx) {
        _ = s.rdb.Del(ctx, iter.Val()).Err()
    }
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-4-4-7 -Force
cd alistirmalar/ders-4-4-7
go mod init ders-4-4-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **TTL ve invalidation stratejileri** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| KEYS * production'da | SCAN iterator kullan |
| Invalidate unutulan write path | Tüm CUD operasyonlarında cache temizle |
| Çok kısa TTL DB yükü | Hit rate ölç; tune et |
| Cache stampede | Singleflight veya lock |

---

## 6. Mini Quiz

**S1:** TTL-only risk?

**S2:** Pipeline faydası?

**S3:** Cache stampede?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Güncelleme TTL'e kadar gecikebilir
**C2:** Birden fazla Redis komutu tek round-trip
**C3:** Aynı key için eşzamanlı DB flood

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Cache metrics: hit rate, miss rate logla. TTL ve invalidation stratejini README'de dokümante et.

---

## Sonraki Ders

→ [Ders 4.5.1 — Kayıt ve bcrypt](05-01-kayit-register-parola-hash-bcrypt-argon2.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
