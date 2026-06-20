# Ders 2.8.3 — Memcache, S3, DynamoDB, etcd, NATS, Badger, ClickHouse

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.8.2

---

## 1. Bu Nedir?

Fiber storage ekosistemi Redis/PostgreSQL dışında birçok backend'i aynı arayüzle sunar. Bu ders, daha niş ama üretimde değerli yedi sürücüyü kapsar:

| Sürücü | Paket | Ne zaman? |
|--------|-------|-----------|
| Memcache | `storage/memcache/v3` | Basit dağıtık cache, Redis alternatifi |
| S3 | `storage/s3/v3` | Sunucusuz, obje depolama |
| DynamoDB | `storage/dynamodb/v3` | AWS managed key-value |
| etcd | `storage/etcd/v3` | Kubernetes ortamı, config paylaşımı |
| NATS | `storage/nats/v3` | Mesaj tabanlı hafif depolama |
| Badger | `storage/badger/v3` | Gömülü LSM, tek makine |
| ClickHouse | `storage/clickhouse/v3` | Analitik + büyük hacim cache |

Hepsi `fiber.Storage` implemente eder; middleware kodu değişmez.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Her altyapı farklı trade-off sunar:

- **Memcache:** Saf cache, TTL odaklı; oturum için Redis kadar zengin değil ama hafif.
- **S3/DynamoDB:** Sunucu yönetmeden ölçeklenen depolama; serverless Fiber deploy'larında mantıklı.
- **etcd:** Zaten cluster config için etcd kullanıyorsan ek servis kurmadan storage alırsın.
- **Badger:** Docker'sız geliştirmede dosya tabanlı, hızlı gömülü depolama.
- **ClickHouse:** Yüksek yazma hacimli sayaç/log cache senaryoları.

Doğru sürücü seçimi operasyon maliyetini ve gecikmeyi doğrudan etkiler.

---

## 3. Nasıl Yapılır?

### Memcache

```go
import "github.com/gofiber/storage/memcache/v3"

store := memcache.New(memcache.Config{
    Servers: []string{"127.0.0.1:11211"},
})
```

### S3

```go
import "github.com/gofiber/storage/s3/v3"

store := s3.New(s3.Config{
    Bucket:   "fiber-storage",
    Region:   "eu-central-1",
    Endpoint: "", // AWS varsayılan; MinIO için custom endpoint
})
```

### DynamoDB

```go
import "github.com/gofiber/storage/dynamodb/v3"

store := dynamodb.New(dynamodb.Config{
    Region:    "eu-central-1",
    TableName: "fiber_storage",
})
```

### etcd

```go
import "github.com/gofiber/storage/etcd/v3"

store := etcd.New(etcd.Config{
    Endpoints:   []string{"http://127.0.0.1:2379"},
    DialTimeout: 5 * time.Second,
})
```

### NATS

```go
import "github.com/gofiber/storage/nats/v3"

store := nats.New(nats.Config{
    Server: "nats://127.0.0.1:4222",
})
```

### Badger (gömülü)

```go
import "github.com/gofiber/storage/badger/v3"

store := badger.New(badger.Config{
    Database: "./badger-data",
})
defer store.Close()
```

### ClickHouse

```go
import "github.com/gofiber/storage/clickhouse/v3"

store := clickhouse.New(clickhouse.Config{
    Host:     "127.0.0.1",
    Port:     9000,
    Database: "default",
    Username: "default",
    Password: "",
    Table:    "fiber_storage",
})
```

### Sürücü değiştirmeden aynı middleware

```go
func setupLimiter(store fiber.Storage) fiber.Handler {
    return limiter.New(limiter.Config{
        Max:        100,
        Expiration: time.Minute,
        Storage:    store, // memcache, s3, badger... fark etmez
    })
}
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. Yerel Badger sürücüsüyle sıfır Docker kurulumu yap; `Set/Get` dene.
2. Memcache veya Redis ile aynı limiter config'ini karşılaştır.
3. S3 için MinIO container başlatıp `Endpoint` ile test et (AWS hesabı gerekmez).
4. Her sürücüde `Close()` çağrısının kaynakları bıraktığını doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| S3'te bucket IAM izinlerini atlamak | `s3:PutObject`, `s3:GetObject` politikalarını kontrol et |
| Badger dizinini git'e commit etmek | `.gitignore`'a `badger-data/` ekle |
| etcd timeout'u çok düşük bırakmak | `DialTimeout` en az birkaç saniye |
| Memcache'i kalıcı oturum sanmak | TTL cache içindir; kritik oturum için Redis/PostgreSQL düşün |
| ClickHouse'u düşük gecikme cache sanmak | Analitik DB; milisaniye SLA için Redis daha uygun |

---

## 6. Mini Quiz

**S1:** Docker kurmadan dosya tabanlı gömülü storage hangisi?

**S2:** AWS serverless ortamında yönetilen key-value için hangi sürücü?

**S3:** Kubernetes cluster'ında zaten etcd varsa neden ayrı Redis kurmayabilirsin?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Badger
**C2:** DynamoDB (veya S3 obje depolama senaryosuna göre)
**C3:** etcd storage sürücüsü aynı arayüzü sağlar

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

`STORAGE_DRIVER` ortam değişkenine göre en az üç farklı sürücüyü (Badger, Redis, Memcache) seçen bir `factory.go` yaz. Her biri için `Set("ping", []byte("pong"), time.Minute)` testi ekle.

---

## Sonraki Ders

→ [Ders 2.8.4 — Storage + session/cache/limiter entegrasyonu](08-04-storage-session-cache-limiter-entegrasyonu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
