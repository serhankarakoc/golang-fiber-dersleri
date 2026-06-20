# Ders 4.3.10 — N+1 sorgu problemi ve çözümü

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.3.9

---

## 1. Bu Nedir?

**N+1 problemi:** 1 sorgu liste getirir, N sorgu her satır için ilişkili veri çeker.

TaskFlow: 20 task listele + her biri için assignee GET → 21 sorgu.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Performans çöker; DB yükü artar. Kullanıcı sayısı arttıkça latency lineer büyür.

---

## 3. Nasıl Yapılır?

Kötü:
```go
tasks, _ := repo.ListTasks(ctx)
for i := range tasks {
    tasks[i].Assignee, _ = repo.GetUser(ctx, tasks[i].AssigneeID) // N sorgu!
}
```

İyi — JOIN:
```go
rows, _ := pool.Query(ctx, `
    SELECT t.id, t.title, u.id, u.name
    FROM tasks t
    LEFT JOIN users u ON u.id = t.assignee_id
    WHERE t.deleted_at IS NULL
    LIMIT $1 OFFSET $2`, limit, offset)
```

İyi — IN batch:
```go
users, _ := repo.GetUsersByIDs(ctx, assigneeIDs) // tek sorgu
userMap := map[int64]User{}
for _, u := range users { userMap[u.ID] = u }
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-10 -Force
cd alistirmalar/ders-4-3-10
go mod init ders-4-3-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **N+1 sorgu problemi ve çözümü** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ORM lazy load farkında olmamak | Log/trace ile sorgu sayısını izle |
| Her ilişki için JOIN cartesian | Dikkatli join veya batch |
| Cache olmadan tekrar tekrar user çekmek | Redis cache (4.4) |
| N+1'i test ortamında fark etmemek | Integration test + query count |

---

## 6. Mini Quiz

**S1:** N+1 nasıl oluşur?

**S2:** JOIN çözümü?

**S3:** IN batch ne zaman?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Döngüde her kayıt için ayrı sorgu
**C2:** Tek sorguda ilişkili veri
**C3:** Çok kolon JOIN karmaşıksa

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Task list endpoint'ini JOIN ile optimize et; önce/sonra sorgu sayısı raporu yaz.

---

## Sonraki Ders

→ [Ders 4.3.11 — Soft delete](03-11-soft-delete-pattern.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
