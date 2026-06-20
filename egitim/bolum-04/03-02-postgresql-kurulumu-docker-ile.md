# Ders 4.3.2 — PostgreSQL kurulumu (Docker ile)

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.3.1

---

## 1. Bu Nedir?

TaskFlow geliştirmede PostgreSQL **Docker Compose** ile çalıştırılır — yerel makineye kalıcı kurulum gerekmez.

```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: taskflow
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: taskflow
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Ekip aynı PG sürümünü kullanır. Volume ile veri container yeniden başlatınca korunur. Production'a yakın ortam sağlar.

---

## 3. Nasıl Yapılır?

```bash
docker compose up -d postgres
docker compose exec postgres psql -U taskflow -d taskflow -c "SELECT version();"
```

DATABASE_URL:
```
postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable
```

Healthcheck (docker-compose):
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U taskflow"]
  interval: 5s
  timeout: 5s
  retries: 5
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-2 -Force
cd alistirmalar/ders-4-3-2
go mod init ders-4-3-2
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **PostgreSQL kurulumu (Docker ile)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Şifreyi repo'ya commit | .env kullan; compose'da env_file |
| Volume olmadan çalışmak | pgdata volume tanımla |
| Port çakışması | 5432 meşgulsa host port değiştir |
| sslmode=disable production'da | Prod'da SSL zorunlu |

---

## 6. Mini Quiz

**S1:** pgdata volume ne için?

**S2:** pg_isready ne yapar?

**S3:** Alpine image avantajı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Veritabanı dosyalarını kalıcı tutar
**C2:** PostgreSQL'in bağlantı kabul ettiğini kontrol eder
**C3:** Küçük image boyutu

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

docker-compose'a pgAdmin veya adminer ekle (opsiyonel). README'ye kurulum adımlarını yaz.

---

## Sonraki Ders

→ [Ders 4.3.3 — pgx pool](03-03-database-sql-pgx-baglanti-pool.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
