# Ders 1.9.8 — crypto/fips140 — FIPS modu

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.9 — Go 1.26 Güvenlik ve Kriptografi

---

## 1. Bu Nedir?

**FIPS 140**, ABD hükümetinin kriptografik modül standartıdır. Go 1.26'da `crypto/fips140` paketi ve **FIPS modu** desteği eklendi. FIPS modunda yalnızca onaylı algoritmalar ve implementasyonlar kullanılır.

```
Normal mod     →  Tüm desteklenen crypto algoritmaları
FIPS 140 modu  →  Onaylı subset; zayıf algoritmalar devre dışı
```

Kamu sektörü, finans ve compliance gerektiren kurumsal müşteriler için kritik.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

| Gereksinim | FIPS modu |
|------------|-----------|
| FedRAMP / devlet ihale | Zorunlu olabilir |
| Bankacılık altyapısı | Audit kolaylığı |
| Kurumsal SLA | "FIPS validated crypto" maddesi |

Fiber API'nin deployment ortamı FIPS gerektiriyorsa:

- Derleme bayrağı veya runtime modu
- TLS cipher suite kısıtlaması
- MD5, RC4, bazı EC eğrileri yasak

Normal startup/SaaS projelerinde FIPS modu **gerekmez** — overhead ve kısıtlama getirir.

---

## 3. Nasıl Yapılır?

### FIPS modunu etkinleştirme

```powershell
# Derleme zamanı — GOEXPERIMENT veya release-specific bayrak
# Release notes: https://go.dev/doc/go1.26

$env:GOFIPS140 = "latest"   # veya "v1.0.0" — sürüme göre
go build -o app-fips.exe ./cmd/api
```

> Tam bayrak adları Go 1.26 dokümantasyonunda — `go doc crypto/fips140` ile güncel kal.

### Program içinde kontrol

```go
package main

import (
    "crypto/fips140"
    "fmt"
)

func main() {
    if fips140.Enabled() {
        fmt.Println("FIPS 140 modu AKTIF")
    } else {
        fmt.Println("FIPS 140 modu kapali")
    }
}
```

### TLS — FIPS uyumlu cipher

```go
import "crypto/tls"

cfg := &tls.Config{
    MinVersion: tls.VersionTLS12,
    // FIPS modunda zayıf cipher'lar otomatik reddedilir
    CipherSuites: nil, // varsayılan FIPS-safe set
}
```

### Fiber deployment notu

FIPS binary'si normal binary'den farklı derlenir — CI/CD pipeline'da ayrı artifact:

```yaml
# örnek CI adımı
- name: Build FIPS
  env:
    GOFIPS140: latest
  run: go build -o api-fips ./cmd/api
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. `go doc crypto/fips140` ile API ve etkinleştirme yolunu oku.
2. Normal ve FIPS modunda `fips140.Enabled()` çıktısını karşılaştır.
3. FIPS modunda reddedilen algoritma dene (ör. MD5 hash) — hata al.
4. TLS sunucusunu FIPS binary ile başlat; handshake test et.
5. Projen için FIPS gerekli mi karar matrisi yaz (3 satır).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Her projede FIPS zorunlu sanmak | Sadece compliance gerektiğinde |
| Normal binary'yi FIPS sanmak | `fips140.Enabled()` ile doğrula |
| FIPS + eski zayıf cipher zorlamak | FIPS modu otomatik kısıtlar |
| Test ortamında FIPS unutmak | CI'da FIPS artifact ayrı test |
| Performans farkını ölçmemek | Benchmark normal vs FIPS |

---

## 6. Mini Quiz

**S1:** FIPS 140 modu ne kısıtlar?

**S2:** `fips140.Enabled()` ne döndürür?

**S3:** Hangi projeler FIPS moduna ihtiyaç duyar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Onaylı olmayan/zayıf kriptografik algoritma ve modülleri devre dışı bırakır.

**C2:** Programın FIPS 140 modunda derlenip çalışıp çalışmadığını.

**C3:** Devlet, finans, sağlık gibi regülasyonlu sektörler; compliance maddesi varsa.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** FIPS readiness değerlendirmesi.

- Fiber API projen için FIPS gerekli mi? Evet/hayır + gerekçe
- Gerekliyse: derleme adımları checklist
- Gerekli değilse: hangi crypto seçimlerinin yeterli olduğu (TLS 1.3, bcrypt/argon2, crypto/rand) — 5 madde

**Başarı kriteri:** FIPS modunun ne zaman açılıp ne zaman gereksiz olduğunu müşteriye anlatabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.10.1 — testing paketi — TestXxx, BenchmarkXxx, ExampleXxx](10-01-testing-paketi-testxxx-benchmarkxxx-examplexxx.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
