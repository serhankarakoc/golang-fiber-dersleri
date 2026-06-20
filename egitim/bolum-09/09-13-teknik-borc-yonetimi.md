# Ders 9.13 — Teknik Borç Yönetimi

🏆 **Seviye:** Uzman  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 9.12

---

## 1. Bu Nedir?

**Teknik borç**, hızlı çözüm için bilinçli olarak ertelenen kaliteli işin maliyetidir.

```
Hızlı hack → kısa vadede hız → uzun vadede yavaşlama, bug, moral düşüşü
```

Ward Cunningham metaforu: Kredi gibi — faiz ödersin.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

- TaskFlow'da "sonra düzeltiriz" birikirse proje yönetilemez
- Borç görünür değilse planlanamaz
- Mühendislik ↔ ürün arasında ortak dil

---

## 3. Nasıl Yapılır?

### Borç türleri

| Tür | Örnek TaskFlow |
|-----|----------------|
| **Kod** | main.go'da 500 satır handler |
| **Test** | Integration test eksik |
| **Dokümantasyon** | OpenAPI güncel değil |
| **Altyapı** | In-memory bus production'da |
| **Tasarım** | God service (TaskService her şeyi yapıyor) |

### Borç kaydı (TECH-DEBT issue)

```markdown
## TECH-042: In-memory event bus
- **Borç:** SSE çok instance'da çalışmaz
- **Faiz:** Her deploy'da bildirim kaybı riski
- **Ödeme:** NATS pub/sub (9.3)
- **Tahmini:** 2 gün
- **Öncelik:** P1 (prod öncesi)
```

### Quadrant (Martin Fowler)

```
         Reckless    Prudent
Deliberate  "Bilinçli hack"  "ADR ile erteleme"
Inadvertent "Bilmeyerek"     "Öğrenince düzelt"
```

### Borç bütçesi

Sprint kapasitesinin **%15–20**'si teknik borç ödemeye ayrılır.

```
Sprint 10: 5 özellik + 1 borç (NATS migration)
```

### Önceliklendirme

| Puan | Kriter |
|------|--------|
| Etki | Prod outage riski? |
| Faiz hızı | Her hafta büyüyor mu? |
| Ödeme maliyeti | 1 gün vs 2 hafta |
| Özellik bağımlılığı | SSE scale blokluyor mu? |

### Refactoring güvenliği

1. Test yaz (yoksa)
2. Küçük adımlar
3. Davranış değişmez (refactor, not rewrite)
4. Her adım yeşil CI
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-13 -Force
cd alistirmalar/ders-9-13
go mod init ders-9-13
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Teknik Borç Yönetimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Borcu görmezden gelmek | Issue tracker'da etiket |
| %100 borç sprinti | Sürekli %15–20 |
| Rewrite her şeyi | Strangler, kademeli |
| Borç = kötü kodlayan | Blameless; sistemik çözüm |
| Ölçülemez borç | Metrik: coverage, complexity, TODO sayısı |

---

## 6. Mini Quiz

**S1:** Teknik borç faizi ne?

**S2:** Borç bütçesi neden %100 değil?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Ertelemenin biriken ek maliyeti (yavaş geliştirme, bug).

**C2:** Özellik gelişimi de devam etmeli; denge gerekli.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

`docs/technical-debt-register.md` — 10 madde, öncelik ve tahmini süre.

---

## Sonraki Ders

→ [Ders 9.14 — Performans bütçesi (performance budget)](09-14-performans-butcesi-performance-budget.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
