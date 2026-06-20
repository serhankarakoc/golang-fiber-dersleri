# Ders 7.4 — Docker Compose — API + PostgreSQL + Redis

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 7.2–7.3

---

## 1. Bu Nedir?

**Docker Compose**, çoklu container'ı tek YAML dosyasıyla tanımlayıp orchestrate eder:

```
docker compose up
    ├── api (Fiber Go)
    ├── postgres (veritabanı)
    └── redis (cache/session)
```

Geliştirici makinesinde production'a yakın ortam — 12-factor X (dev/prod parity).
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- "PostgreSQL kur" adımını ortadan kaldırır
- Yeni geliştirici: `git clone` → `docker compose up` → çalışır
- Integration/E2E test ortamı
- Staging preview environment temeli

---

## 3. Nasıl Yapılır?

### `docker-compose.yml`

```yaml
# docker-compose.yml
services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8080:8080"
    environment:
      APP_ENV: development
      PORT: "8080"
      DATABASE_URL: postgres://app:secret@postgres:5432/appdb?sslmode=disable
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET: dev-jwt-secret-change-in-prod
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
    restart: unless-stopped
    networks:
      - backend

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: appdb
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./migrations/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d appdb"]
      interval: 5s
      timeout: 3s
      retries: 5
    networks:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    command: redis-server --appendonly yes
    volumes:
      - redisdata:/data
    networks:
      - backend

volumes:
  pgdata:
  redisdata:

networks:
  backend:
```

### Override — lokal geliştirme

```yaml
# docker-compose.override.yml (gitignore veya commit — takım kararı)
services:
  api:
    build:
      target: builder   # hot reload için air kullanıyorsanız
    volumes:
      - .:/src
    command: air -c .air.toml
```

### Komutlar

```powershell
docker compose up -d --build
docker compose logs -f api
docker compose ps
docker compose down          # volume korur
docker compose down -v       # volume siler — dikkat!
docker compose exec postgres psql -U app -d appdb
```

### Go uygulaması — bağlantı bekleme

```go
func waitForDB(url string, timeout time.Duration) (*sql.DB, error) {
    deadline := time.Now().Add(timeout)
    for time.Now().Before(deadline) {
        db, err := sql.Open("pgx", url)
        if err == nil {
            if err = db.Ping(); err == nil {
                return db, nil
            }
            db.Close()
        }
        time.Sleep(time.Second)
    }
    return nil, fmt.Errorf("db hazır değil")
}
```

### Migration servisi (opsiyonel)

```yaml
  migrate:
    image: migrate/migrate
    volumes:
      - ./migrations:/migrations
    command: ["-path", "/migrations", "-database", "postgres://app:secret@postgres:5432/appdb?sslmode=disable", "up"]
    depends_on:
      postgres:
        condition: service_healthy
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `docker compose up --build` ile tüm stack'i ayağa kaldır.
2. API'den `/health` ve bir DB endpoint'i test et.
3. `docker compose down -v` ile temiz başlangıç yap.
4. Notları `notlarim/7.4.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `depends_on` yeter sanmak | `condition: service_healthy` |
| Prod secret compose'da | `.env` + `.env.example`; prod'da K8s secrets |
| Port çakışması 5432 | Host port değiştir: `5433:5432` |
| Volume backup yok | Ders 7.16 |
| ARM/AMD64 uyumsuzluğu | `platform: linux/amd64` belirt |

---

## 6. Mini Quiz

**S1:** `depends_on: condition: service_healthy` ne sağlar?  
**S2:** Named volume avantajı nedir?  
**S3:** Compose'da servisler birbirini nasıl bulur?  
**S4:** `docker compose down -v` tehlikesi nedir?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** API, PostgreSQL gerçekten hazır olmadan başlamaz.  
**C2:** Container silinse bile veri kalır; kalıcı depolama.  
**C3:** Docker DNS — servis adı hostname (`postgres`, `redis`).  
**C4:** Tüm named volume'ları siler; DB verisi kaybolur.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** Compose stack + Makefile: `make up`, `make down`, `make logs`, `make psql`. README'de "5 dakikada başlangıç" bölümü.

---

## Sonraki Ders

→ [Ders 7.5 — Ortam ayrımı: dev / staging / prod](07-05-ortam-ayrimi-dev-staging-prod.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
