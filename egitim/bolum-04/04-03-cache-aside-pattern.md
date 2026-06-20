# Ders 4.4.3 — Cache-aside pattern

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.4.2

---

## 1. Bu Nedir?

**Cache-aside:** Uygulama önce cache'e bakar; yoksa DB'den okur ve cache'e yazar.

```
GET task/42:
  1. Redis GET taskflow:task:42
  2. miss → PostgreSQL SELECT
  3. Redis SET + TTL
  4. döndür
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Sık okunan task detayı DB yükünü %90 azaltabilir. Cache-aside en yaygın ve anlaşılır pattern'dir.

---

## 3. Nasıl Yapılır?

```go
func (s *TaskService) GetByID(ctx context.Context, id int64) (*repository.Task, error) {
    key := fmt.Sprintf("taskflow:task:%d", id)

    if val, err := s.rdb.Get(ctx, key).Result(); err == nil {
        var t repository.Task
        if json.Unmarshal([]byte(val), &t) == nil {
            return &t, nil
        }
    }

    task, err := s.repo.GetByID(ctx, id)
    if err != nil {
        return nil, err
    }

    if b, err := json.Marshal(task); err == nil {
        _ = s.rdb.Set(ctx, key, b, 5*time.Minute).Err()
    }
    return task, nil
}

func (s *TaskService) Update(ctx context.Context, id int64, title string) (*repository.Task, error) {
    task, err := s.repo.Update(ctx, id, title)
    if err != nil {
        return nil, err
    }
    _ = s.rdb.Del(ctx, fmt.Sprintf("taskflow:task:%d", id)).Err()
    return task, nil
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-4-3 -Force
cd alistirmalar/ders-4-4-3
go mod init ders-4-4-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Cache-aside pattern** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Invalidate unutmak | Update/Delete'te cache sil |
| TTL olmadan cache | Stale data riski |
| Cache failure'da 500 | Redis down → DB fallback |
| Büyük objeleri cache'lemek | Boyut limiti koy |

---

## 6. Mini Quiz

**S1:** Cache-aside akışı?

**S2:** Invalidate ne zaman?

**S3:** Redis down olursa?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Read cache → miss DB → write cache
**C2:** Veri değişince
**C3:** DB'den oku; degrade gracefully

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskService'e cache-aside ekle; log'da cache hit/miss say.

---

## Sonraki Ders

→ [Ders 4.4.4 — Fiber cache middleware](04-04-fiber-cache-middleware-redis-storage.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
