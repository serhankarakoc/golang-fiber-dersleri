# Ders 4.4.1 — Redis kurulumu (Docker)

🟡 **Seviye:** Orta  
**Süre:** 20 dk  
**Ön koşul:** 4.3.12

---

## 1. Bu Nedir?

**Redis**, bellek içi key-value store'dur. TaskFlow'da cache, session, rate limit için kullanılır.

Docker Compose:
```yaml
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redisdata:/data
    command: redis-server --appendonly yes
volumes:
  redisdata:
```
Günlük hayat analojisi:

> Kurye şirketi gibidir: isteği paketler, adresi (URL) okur, zaman aşımında geri döner. `HostClient` tek adrese, `LBClient` birden fazla sunucuya yük dağıtır — tıpkı şubeler arası kurye ağı gibi.


---

## 2. Neden Lazım?

PostgreSQL disk tabanlıdır; sık okunan veri için yavaş. Redis ms altı latency ile cache katmanı sağlar.

---

## 3. Nasıl Yapılır?

```bash
docker compose up -d redis
docker compose exec redis redis-cli ping
# PONG

docker compose exec redis redis-cli SET taskflow:ping ok EX 60
docker compose exec redis redis-cli GET taskflow:ping
```

REDIS_URL:
```
redis://localhost:6379/0
```

Healthcheck:
```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 5s
```
### Üretim ipuçları

- Her istekte yeni client oluşturma; `AcquireClient` / pool kullan.
- Outbound timeout her zaman tanımla; sonsuz bekleyen goroutine leak yapar.
- Retry sadece idempotent isteklerde (GET); POST'ta dikkatli ol.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-4-1 -Force
cd alistirmalar/ders-4-4-1
go mod init ders-4-4-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Redis kurulumu (Docker)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Redis'i production'da şifresiz bırakmak | requirepass veya ACL |
| 6379'i public açmak | Sadece internal network |
| Persistence ihtiyacını yok saymak | AOF/RDB stratejisi belirle |
| Key namespace kullanmamak | taskflow: prefix |

---

## 6. Mini Quiz

**S1:** Redis ne tür veri store?

**S2:** appendonly ne?

**S3:** DB 0 ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** In-memory key-value
**C2:** AOF persistence modu
**C3:** Varsayılan Redis logical database

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

docker-compose redis servisine healthcheck ve volume ekle; README'ye redis-cli komutlarını yaz.

---

## Sonraki Ders

→ [Ders 4.4.2 — go-redis](04-02-go-redis-client.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
