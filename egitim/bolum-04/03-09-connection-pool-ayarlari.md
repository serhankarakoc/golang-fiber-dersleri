# Ders 4.3.9 — Connection pool ayarları

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.3.8

---

## 1. Bu Nedir?

pgxpool **MaxConns**, **MinConns**, **MaxConnLifetime** ile havuz davranışını ayarlar.

TaskFlow varsayılan: MaxConns=20, MinConns=2 — trafiğe göre tune edilir.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

MaxConns çok yüksekse PostgreSQL max_connections aşılır. Çok düşükse istekler bekler. Lifetime eski bağlantıları yeniler (LB failover).

---

## 3. Nasıl Yapılır?

```go
cfg, _ := pgxpool.ParseConfig(databaseURL)
cfg.MaxConns = int32(cfgFromEnv("DB_MAX_CONNS", 20))
cfg.MinConns = int32(cfgFromEnv("DB_MIN_CONNS", 2))
cfg.MaxConnLifetime = time.Hour
cfg.MaxConnIdleTime = 30 * time.Minute
cfg.HealthCheckPeriod = time.Minute

pool, _ := pgxpool.NewWithConfig(ctx, cfg)
```

İzleme:
```go
stat := pool.Stat()
log.Printf("pool: acquired=%d idle=%d total=%d",
    stat.AcquiredConns(), stat.IdleConns(), stat.TotalConns())
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-3-9 -Force
cd alistirmalar/ders-4-3-9
go mod init ders-4-3-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Connection pool ayarları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Default pool sınırsız sanmak | MaxConns explicit ayarla |
| Prod'da dev ayarı | Ortama göre config |
| Pool stat izlememek | Metrics'e ekle |
| Her replica için aynı MaxConns | Toplam bağlantıyı hesapla |

---

## 6. Mini Quiz

**S1:** MaxConns ne sınırlar?

**S2:** MinConns neden?

**S3:** MaxConnLifetime?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Eşzamanlı açık bağlantı sayısı
**C2:** Soğuk başlangıç gecikmesini azaltır
**C3:** Eski bağlantıları periyodik yeniler

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Load test (vegeta/k6) ile pool stat logla; optimal MaxConns tahmini yap.

---

## Sonraki Ders

→ [Ders 4.3.10 — N+1 problemi](03-10-n-1-sorgu-problemi-ve-cozumu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
