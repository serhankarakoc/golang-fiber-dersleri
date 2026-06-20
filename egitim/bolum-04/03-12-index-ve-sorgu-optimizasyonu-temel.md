# Ders 4.3.12 — Index ve sorgu optimizasyonu (temel)

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.3.11

---

## 1. Bu Nedir?

**Index**, sorgu hızlandıran B-tree yapısıdır. Sık filtrelenen/sıralanan kolonlara index eklenir.

```sql
CREATE INDEX idx_tasks_status_created ON tasks (status, created_at DESC)
WHERE deleted_at IS NULL;

EXPLAIN ANALYZE
SELECT id, title FROM tasks
WHERE status = 'open' AND deleted_at IS NULL
ORDER BY created_at DESC LIMIT 20;
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Milyon satırda seq scan saniyeler sürer; index ms seviyesine indirir. Yanlış index yazma/okuma maliyetini artırır.

---

## 3. Nasıl Yapılır?

```sql
-- Sık sorgu: assignee'ye göre açık tasklar
CREATE INDEX idx_tasks_assignee_status ON tasks (assignee_id, status)
WHERE deleted_at IS NULL;

-- Email lookup (login)
CREATE UNIQUE INDEX idx_users_email ON users (email) WHERE deleted_at IS NULL;
```

Go tarafında gereksiz kolon seçme:
```go
// Kötü: SELECT *
// İyi:
`SELECT id, title, status FROM tasks WHERE id = $1`
```

Vacuum/analyze (ops):
```sql
ANALYZE tasks;
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-12 -Force
cd alistirmalar/ders-4-3-12
go mod init ders-4-3-12
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Index ve sorgu optimizasyonu (temel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Her kolona index | Yazma yavaşlar; seçici ol |
| EXPLAIN kullanmamak | Planı görmeden optimize etme |
| Index'e uymayan ORDER BY | Index kolon sırasına dikkat |
| LIKE '%x%' index beklentisi | Leading wildcard index kullanamaz |

---

## 6. Mini Quiz

**S1:** EXPLAIN ANALYZE ne gösterir?

**S2:** Composite index sırası?

**S3:** Partial index ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Sorgu planı ve gerçek süre
**C2:** Eşitlik filtresi önce, range sonra
**C3:** WHERE koşullu alt küme indeksi

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskFlow slow query logla; en yavaş 3 sorgu için EXPLAIN raporu ve index önerisi yaz.

---

## Sonraki Ders

→ [Ders 4.4.1 — Redis kurulumu](04-01-redis-kurulumu-docker.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
