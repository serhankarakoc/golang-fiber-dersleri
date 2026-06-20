# Ders 4.2.6 — Filtreleme ve sıralama: ?sort=created_at&order=desc

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.2.5

---

## 1. Bu Nedir?

İstemci listeyi **filtreleyip sıralayabilir:**

```
GET /v1/tasks?status=open&assignee=5&sort=created_at&order=desc
GET /v1/tasks?q=fiber&sort=due_date&order=asc
```

Query parametreleri filtre (WHERE) ve sıralama (ORDER BY) belirler.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Tüm task'ları client'ta filtrelemek verimsiz. DB indeksli kolonlarda filtre yapmak hızlıdır.

---

## 3. Nasıl Yapılır?

```go
type TaskFilter struct {
    Status   string
    Assignee *int64
    Query    string
    Sort     string
    Order    string
}

func (r *PostgresTaskRepo) ListFiltered(ctx context.Context, f TaskFilter, page, limit int) ([]Task, int64, error) {
    allowedSort := map[string]string{
        "created_at": "created_at",
        "due_date":   "due_date",
        "title":      "title",
    }
    sortCol := allowedSort[f.Sort]
    if sortCol == "" {
        sortCol = "created_at"
    }
    order := "DESC"
    if strings.EqualFold(f.Order, "asc") {
        order = "ASC"
    }

    qb := sq.Select("id", "title", "status").From("tasks").Where("deleted_at IS NULL")
    if f.Status != "" {
        qb = qb.Where(sq.Eq{"status": f.Status})
    }
    if f.Query != "" {
        qb = qb.Where("title ILIKE ?", "%"+f.Query+"%")
    }
    qb = qb.OrderBy(sortCol + " " + order).Limit(uint64(limit)).Offset(uint64((page-1)*limit))
    // squirrel veya manuel parametreli SQL
}
```

**Whitelist zorunlu:** Kullanıcı girdisini doğrudan ORDER BY'a koyma (SQL injection).
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-6 -Force
cd alistirmalar/ders-4-2-6
go mod init ders-4-2-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Filtreleme ve sıralama: ?sort=created_at&order=desc** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ORDER BY'da ham kullanıcı girdisi | Whitelist ile sütun seç |
| ILIKE'de index yok | Sık aranan kolonlara index |
| Çok fazla filtre kombinasyonu | Dokümante et; desteklenmeyeni yok say |
| Default sort belirsiz | created_at DESC varsayılan |

---

## 6. Mini Quiz

**S1:** Whitelist neden gerekli?

**S2:** ILIKE ne yapar?

**S3:** q parametresi tipik kullanım?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** SQL injection önleme
**C2:** Case-insensitive pattern eşleme (PostgreSQL)
**C3:** Başlıkta metin arama

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

TaskFilter'a due_before/due_after tarih filtresi ekle; OpenAPI query param dokümantasyonu yaz.

---

## Sonraki Ders

→ [Ders 4.2.7 — CRUD endpoint'leri](02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
