# Ders 4.3.4 — Migration: golang-migrate veya goose

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.3.3

---

## 1. Bu Nedir?

**Migration**, veritabanı şema değişikliklerini versiyonlu SQL dosyalarıyla yönetir.

```
migrations/
├── 000001_create_users.up.sql
├── 000001_create_users.down.sql
├── 000002_create_tasks.up.sql
└── 000002_create_tasks.down.sql
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Manuel ALTER TABLE ekip ve ortamlar arasında kaybolur. Migration dosyaları git'te; CI/CD otomatik uygular.

---

## 3. Nasıl Yapılır?

```sql
-- migrations/000001_create_users.up.sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- migrations/000001_create_users.down.sql
DROP TABLE IF EXISTS users;
```

golang-migrate:
```bash
go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest
migrate -path migrations -database "$DATABASE_URL" up
migrate -path migrations -database "$DATABASE_URL" down 1
```

Makefile:
```makefile
migrate:
	migrate -path migrations -database "$(DATABASE_URL)" up
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-4 -Force
cd alistirmalar/ders-4-3-4
go mod init ders-4-3-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Migration: golang-migrate veya goose** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Down migration yazmamak | Geri alma için down.sql şart |
| Migration'ı manuel prod'da çalıştırmak | CI/CD pipeline'a ekle |
| Veri migration'ını schema ile karıştırmak | Ayrı dosya/adım |
| Çakışan versiyon numarası | Sıralı numara; ekip koordinasyonu |

---

## 6. Mini Quiz

**S1:** up vs down?

**S2:** Migration neden git'te?

**S3:** goose alternatifi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** up uygular; down geri alır
**C2:** Şema değişikliği kod review'dan geçer
**C3:** Go tabanlı migration aracı

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

tasks tablosu migration'ı yaz; status enum CHECK constraint ekle. make migrate hedefi çalışsın.

---

## Sonraki Ders

→ [Ders 4.3.5 — Repository pattern](03-05-repository-pattern-sql-sorgulari.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
