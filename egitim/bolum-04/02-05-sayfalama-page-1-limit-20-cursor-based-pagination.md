# Ders 4.2.5 — Sayfalama: ?page=1&limit=20, cursor-based pagination

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.2.4

---

## 1. Bu Nedir?

Büyük listeleri tek seferde döndürmek performansı öldürür. **Sayfalama** veriyi parçalara böler.

**Offset (page/limit):** `?page=2&limit=20` → 21-40 arası kayıtlar
**Cursor:** `?cursor=eyJpZCI6MTAwfQ&limit=20` → son görülen ID'den sonrası

TaskFlow varsayılan: page=1, limit=20, max limit=100.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

10.000 task'ı tek JSON'da döndürmek hem DB hem network hem bellek yükü yaratır. Mobil istemci sayfa sayfa yükler.

---

## 3. Nasıl Yapılır?

Offset pagination:

```go
func (r *PostgresTaskRepo) List(ctx context.Context, page, limit int) ([]Task, int64, error) {
    offset := (page - 1) * limit
    var total int64
    _ = r.pool.QueryRow(ctx, `SELECT COUNT(*) FROM tasks WHERE deleted_at IS NULL`).Scan(&total)

    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE deleted_at IS NULL
         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)
    // ...
    return tasks, total, err
}
```

Cursor pagination (büyük tablolar):
```go
func (r *PostgresTaskRepo) ListAfter(ctx context.Context, cursor int64, limit int) ([]Task, error) {
    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE id > $1 AND deleted_at IS NULL
         ORDER BY id LIMIT $2`, cursor, limit)
    // ...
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
mkdir alistirmalar/ders-4-2-5 -Force
cd alistirmalar/ders-4-2-5
go mod init ders-4-2-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Sayfalama: ?page=1&limit=20, cursor-based pagination** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Limit üst sınırı olmaması | Max 100 gibi cap koy |
| page=0 veya negatif | Normalize et: min 1 |
| COUNT(*) her istekte pahalı | Büyük tabloda cursor veya tahmini total |
| Offset derin sayfalarda yavaş | Milyon satırda cursor tercih et |

---

## 6. Mini Quiz

**S1:** Offset vs cursor?

**S2:** meta.total ne işe yarar?

**S3:** Default limit neden 20?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Offset basit; cursor büyük veride stabil performans
**C2:** Toplam kayıt sayısı; UI sayfa sayısı hesaplar
**C3:** UX ve performans dengesi

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Task listesine cursor-based alternatif endpoint ekle: GET /v1/tasks/cursor?after_id=100&limit=20

---

## Sonraki Ders

→ [Ders 4.2.6 — Filtreleme](02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
