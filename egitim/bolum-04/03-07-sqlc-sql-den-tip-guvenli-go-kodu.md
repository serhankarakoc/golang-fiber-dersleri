# Ders 4.3.7 — sqlc — SQL'den tip güvenli Go kodu

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.3.6

---

## 1. Bu Nedir?

**sqlc**, SQL dosyalarını okuyup tip güvenli Go repository kodu üretir. Runtime ORM değil; compile-time code generation.

```
queries/tasks.sql  →  internal/db/tasks.sql.go (generated)
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

El yazımı Scan hataları compile time'da yakalanır. SQL açık kalır; GORM magic query yok.

---

## 3. Nasıl Yapılır?

```yaml
# sqlc.yaml
version: "2"
sql:
  - engine: "postgresql"
    queries: "queries/"
    schema: "migrations/"
    gen:
      go:
        package: "db"
        out: "internal/db"
```

```sql
-- queries/tasks.sql
-- name: GetTask :one
SELECT id, title, status, created_at FROM tasks
WHERE id = $1 AND deleted_at IS NULL;

-- name: CreateTask :one
INSERT INTO tasks (title) VALUES ($1)
RETURNING id, title, status, created_at;
```

```bash
sqlc generate
```

Kullanım:
```go
queries := db.New(pool)
task, err := queries.GetTask(ctx, 42)
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-7 -Force
cd alistirmalar/ders-4-3-7
go mod init ders-4-3-7
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SQL'den tip güvenli Go kodu** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Generated kodu elle edit | sqlc regenerate ile güncelle |
| Schema sync eksik | migrations/ sqlc schema kaynağı |
| sqlc + raw SQL karışık | Tutarlı strateji seç |
| Generate'i CI'da unutmak | make generate hedefi |

---

## 6. Mini Quiz

**S1:** sqlc ORM mü?

**S2:** :one :many ne?

**S3:** Avantaj?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hayır; SQL'den Go kodu üretir
**C2:** Dönüş satır sayısı hint'i
**C3:** Tip güvenliği ve explicit SQL

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskFlow task sorgularını sqlc'ye taşı; Makefile'a sqlc generate ekle.

---

## Sonraki Ders

→ [Ders 4.3.8 — ent ORM](03-08-ent-schema-first-orm-alternatif.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
