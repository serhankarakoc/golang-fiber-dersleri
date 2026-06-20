# Ders 4.3.8 — ent — schema-first ORM (alternatif)

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.3.7

---

## 1. Bu Nedir?

**ent** (Facebook), Go schema-first ORM'dir. Entity şeması Go kodu; migration ve CRUD codegen üretir.

TaskFlow alternatif stack: pgx+sqlc yerine ent — ekip tercihine bağlı.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Karmaşık ilişkiler (edge) ve graph traversal ent'te kolay. Tip güvenli query builder sunar. sqlc'den farklı: schema Go'da tanımlanır.

---

## 3. Nasıl Yapılır?

```go
// ent/schema/task.go
package schema

import (
    "entgo.io/ent"
    "entgo.io/ent/schema/field"
)

type Task struct { ent.Schema }

func (Task) Fields() []ent.Field {
    return []ent.Field{
        field.String("title").NotEmpty(),
        field.String("status").Default("open"),
    }
}
```

```bash
go run -mod=mod entgo.io/ent/cmd/ent generate ./ent/schema
```

Kullanım:
```go
client, _ := ent.Open("postgres", dsn)
task, err := client.Task.Create().SetTitle("Fiber").Save(ctx)
tasks, err := client.Task.Query().Where(task.StatusEQ("open")).All(ctx)
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-8 -Force
cd alistirmalar/ders-4-3-8
go mod init ders-4-3-8
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **schema-first ORM (alternatif)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| ent + raw SQL karışık | Strateji seç; ikisini bilinçli kullan |
| Schema değişince regenerate unutmak | ent generate CI'da |
| Küçük projede ent ağırlığı | Basit CRUD'da sqlc yeterli olabilir |
| Edge tanımını atlama | İlişkiler schema'da explicit |

---

## 6. Mini Quiz

**S1:** ent schema-first ne demek?

**S2:** sqlc vs ent?

**S3:** Ne zaman ent?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Şema Go kodunda; SQL codegen
**C2:** sqlc SQL yazarsın; ent Go schema yazarsın
**C3:** Karmaşık ilişki graph'ları

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Task-User ilişkisini ent edge ile kur; assigned tasks query yaz.

---

## Sonraki Ders

→ [Ders 4.3.9 — Connection pool](03-09-connection-pool-ayarlari.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
