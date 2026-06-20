# Ders 4.3.6 — Transaction: Begin, Commit, Rollback

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.3.5

---

## 1. Bu Nedir?

**Transaction**, birden fazla SQL işlemini atomik yapar — hepsi başarılı veya hiçbiri.

TaskFlow örneği: görev oluştur + aktivite logu kaydı tek transaction'da.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

İlk INSERT başarılı, ikinci fail olursa yarım veri kalır. Transaction ACID garantisi verir.

---

## 3. Nasıl Yapılır?

```go
func (r *PostgresTaskRepo) CreateWithLog(ctx context.Context, title string, userID int64) (*Task, error) {
    tx, err := r.pool.Begin(ctx)
    if err != nil {
        return nil, err
    }
    defer tx.Rollback(ctx) // commit olmazsa geri al

    var t Task
    err = tx.QueryRow(ctx,
        `INSERT INTO tasks (title) VALUES ($1) RETURNING id, title, status, created_at`, title,
    ).Scan(&t.ID, &t.Title, &t.Status, &t.CreatedAt)
    if err != nil {
        return nil, err
    }

    _, err = tx.Exec(ctx,
        `INSERT INTO activity_logs (user_id, action, task_id) VALUES ($1, 'create', $2)`,
        userID, t.ID,
    )
    if err != nil {
        return nil, err
    }

    if err := tx.Commit(ctx); err != nil {
        return nil, err
    }
    return &t, nil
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
mkdir alistirmalar/ders-4-3-6 -Force
cd alistirmalar/ders-4-3-6
go mod init ders-4-3-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Transaction: Begin, Commit, Rollback** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Commit unutmak | defer Rollback + başarıda Commit |
| Uzun transaction | Kısa tut; lock süresini azalt |
| Transaction içinde HTTP çağrısı | Sadece DB işlemleri |
| Nested transaction karmaşası | pgx savepoint veya tek tx |

---

## 6. Mini Quiz

**S1:** defer Rollback neden güvenli?

**S2:** ACID ne?

**S3:** Ne zaman transaction?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Commit sonrası Rollback no-op
**C2:** Atomicity, Consistency, Isolation, Durability
**C3:** Birden fazla yazma atomik olmalıysa

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Transfer benzeri: task assignee değiştir + log — tek transaction. Test: hata durumunda rollback.

---

## Sonraki Ders

→ [Ders 4.3.7 — sqlc](03-07-sqlc-sql-den-tip-guvenli-go-kodu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
