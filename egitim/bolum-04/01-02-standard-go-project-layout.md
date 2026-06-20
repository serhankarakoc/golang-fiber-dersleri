# Ders 4.1.2 — Standard Go Project Layout

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 4.1.1

---

## 1. Bu Nedir?

[Standard Go Project Layout](https://github.com/golang-standards/project-layout), Go projelerinde klasör yapısı için yaygın kabul görmüş bir rehberdir.

**Önemli not:** Bu bir resmi Go standardı değil; topluluk konsensüsüdür. Küçük projelerde her klasör gerekmez.

```
taskflow/
├── cmd/
│   └── api/main.go          # Çalıştırılabilir giriş noktası
├── internal/                # Dışarıdan import edilemez
│   ├── config/
│   ├── handler/
│   ├── service/
│   └── repository/
├── pkg/                     # Dış projeler import edebilir
│   └── response/
├── migrations/              # SQL migration dosyaları
├── docker-compose.yml
├── Makefile
├── go.mod
└── .env.example
```

`internal/` paketi Go derleyicisi tarafından dışarıdan import edilemez — bu bir dil özelliğidir.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Tutarlı klasör yapısı olmadan:
- Yeni geliştirici "config nerede?" diye 20 dakika kaybeder.
- `main.go` 800 satıra şişer.
- Test dosyaları dağınık kalır.

TaskFlow gibi büyüyen bir API'de `cmd/`, `internal/`, `migrations/` ayrımı CI/CD ve Docker build süreçlerini de kolaylaştırır.

---

## 3. Nasıl Yapılır?

### Klasörleri oluştur

```bash
mkdir -p cmd/api internal/{config,handler,service,repository,middleware}          pkg/response migrations
go mod init github.com/you/taskflow
```

### go.mod

```go
module github.com/you/taskflow

go 1.23

require (
    github.com/gofiber/fiber/v3 v3.0.0
    github.com/jackc/pgx/v5 v5.7.0
    github.com/redis/go-redis/v9 v9.7.0
)
```

### docker-compose.yml (PostgreSQL + Redis)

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

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  pgdata:
```

### .env.example

```env
APP_PORT=3000
DATABASE_URL=postgres://taskflow:secret@localhost:5432/taskflow?sslmode=disable
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=degistir-bunu-32-karakter-minimum
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. Yukarıdaki klasör yapısını oluştur.
2. `docker compose up -d` ile PostgreSQL ve Redis'i başlat.
3. `psql` veya `docker exec` ile bağlantıyı doğrula:

```bash
docker compose exec postgres psql -U taskflow -c "SELECT 1"
docker compose exec redis redis-cli ping
```

4. `tree` veya `dir /s` ile yapının doğru olduğunu kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Her şeyi kök dizine koymak | `cmd/`, `internal/`, `pkg/` ayrımını kullan |
| `internal/` paketini dışarı export etmeye çalışmak | Paylaşılacak kod `pkg/` altına |
| `.env` dosyasını git'e commit etmek | Sadece `.env.example` commit et |
| Layout'u küçük script için aşırı kullanmak | Tek dosyalık araçta layout gerekmez |

---

## 6. Mini Quiz

**S1:** `internal/` paketinin özelliği nedir?

**S2:** `cmd/api/` ne içerir?

**S3:** `migrations/` klasörü ne için?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go derleyicisi dış modüllerin import etmesini engeller
**C2:** Çalıştırılabilir uygulamanın `main` fonksiyonu
**C3:** Veritabanı şema değişiklik SQL dosyaları

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskFlow layout'unu oluştur; `README.md` içine klasör ağacını ve her klasörün sorumluluğunu 1 cümleyle açıkla.

---

## Sonraki Ders

→ [Ders 4.1.3 — cmd/api/main.go](01-03-cmd-api-main-go-giris-noktasi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
