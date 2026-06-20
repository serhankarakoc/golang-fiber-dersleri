# Ders 4.3.11 — Soft delete pattern

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.3.10

---

## 1. Bu Nedir?

**Soft delete**, kaydı fiziksel silmek yerine `deleted_at` timestamp işaretler.

```sql
ALTER TABLE tasks ADD COLUMN deleted_at TIMESTAMPTZ;
-- DELETE yerine:
UPDATE tasks SET deleted_at = NOW() WHERE id = $1;
-- Okuma:
SELECT * FROM tasks WHERE deleted_at IS NULL;
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Yanlışlıkla silinen task geri getirilebilir. Audit ve compliance için geçmiş korunur. FK cascade sorunları azalır.

---

## 3. Nasıl Yapılır?

```go
func (r *PostgresTaskRepo) Delete(ctx context.Context, id int64) error {
    tag, err := r.pool.Exec(ctx,
        `UPDATE tasks SET deleted_at = NOW() WHERE id = $1 AND deleted_at IS NULL`, id)
    if err != nil {
        return err
    }
    if tag.RowsAffected() == 0 {
        return ErrNotFound
    }
    return nil
}

func (r *PostgresTaskRepo) List(ctx context.Context, limit, offset int) ([]Task, error) {
    rows, err := r.pool.Query(ctx,
        `SELECT id, title FROM tasks WHERE deleted_at IS NULL
         ORDER BY id LIMIT $1 OFFSET $2`, limit, offset)
    // ...
}
```

Partial index:
```sql
CREATE INDEX idx_tasks_active ON tasks (id) WHERE deleted_at IS NULL;
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-11 -Force
cd alistirmalar/ders-4-3-11
go mod init ders-4-3-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Soft delete pattern** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| WHERE deleted_at IS NULL unutmak | Tüm SELECT'lere ekle |
| Unique constraint soft delete çakışması | Partial unique index kullan |
| Soft delete + hard delete karışıklığı | Politika net olsun |
| deleted_at index yok | Performans için partial index |

---

## 6. Mini Quiz

**S1:** Soft delete vs hard delete?

**S2:** Partial index faydası?

**S3:** Restore nasıl?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Soft: işaretle; hard: satır sil
**C2:** Sadece aktif kayıtları indeksler
**C3:** deleted_at = NULL yap

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Soft delete + Restore endpoint (admin): PATCH /v1/tasks/:id/restore.

---

## Sonraki Ders

→ [Ders 4.3.12 — Index optimizasyonu](03-12-index-ve-sorgu-optimizasyonu-temel.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
