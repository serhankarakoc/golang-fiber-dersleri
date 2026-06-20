# Ders 4.3.1 — SQL temelleri — SELECT, INSERT, UPDATE, DELETE, JOIN

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 4.2.14

---

## 1. Bu Nedir?

**SQL**, ilişkisel veritabanına sorgu dilidir. TaskFlow'da temel operasyonlar:

- **SELECT** — okuma
- **INSERT** — ekleme
- **UPDATE** — güncelleme
- **DELETE** — silme
- **JOIN** — tabloları birleştirme
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Go kodu yazmadan önce SQL'i psql'de test etmek sorgu doğruluğunu hızlandırır. JOIN ile task + assignee tek sorguda gelir.

---

## 3. Nasıl Yapılır?

TaskFlow şeması:

```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE tasks (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    status TEXT DEFAULT 'open',
    assignee_id BIGINT REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Temel sorgular:
```sql
-- INSERT
INSERT INTO tasks (title, assignee_id) VALUES ('Fiber öğren', 1) RETURNING *;

-- SELECT
SELECT id, title, status FROM tasks WHERE status = 'open' ORDER BY created_at DESC;

-- UPDATE
UPDATE tasks SET status = 'done' WHERE id = 42;

-- DELETE
DELETE FROM tasks WHERE id = 42;

-- JOIN
SELECT t.id, t.title, u.name AS assignee
FROM tasks t
LEFT JOIN users u ON u.id = t.assignee_id
WHERE t.status = 'open';
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-1 -Force
cd alistirmalar/ders-4-3-1
go mod init ders-4-3-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SELECT, INSERT, UPDATE, DELETE, JOIN** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| SELECT * her yerde | Sadece gerekli kolonları seç |
| JOIN yerine N+1 | İlişkili veriyi tek sorguda al |
| WHERE'siz UPDATE/DELETE | Her zaman koşul koy |
| String birleştirme ile SQL | Parametreli sorgu ($1) kullan |

---

## 6. Mini Quiz

**S1:** LEFT JOIN ne zaman?

**S2:** RETURNING ne yapar?

**S3:** Foreign key faydası?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Sağ tabloda eşleşme olmasa da sol satırları getir
**C2:** INSERT/UPDATE sonrası satır döndürür
**C3:** Referans bütünlüğü sağlar

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

projects tablosu ekle; tasks.project_id FK ile bağla. 3 tablolu JOIN sorgusu yaz.

---

## Sonraki Ders

→ [Ders 4.3.2 — PostgreSQL Docker](03-02-postgresql-kurulumu-docker-ile.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
