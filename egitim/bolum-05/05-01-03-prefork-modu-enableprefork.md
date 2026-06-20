# Ders 5.1.3 — Prefork modu (`EnablePrefork`)

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.1.2

---

## 1. Bu Nedir?

**Prefork**, ana process'in birden fazla **child worker process** fork etmesidir. Fiber v3'te `fiber.ListenConfig{EnablePrefork: true}` ile etkinleştirilir (v2'deki `Config.Prefork` yerine).

Her child kendi bellek alanına sahiptir; OS seviyesinde bağlantı dağıtımı yapılır. Go'nun goroutine modeline **ek** bir paralellik katmanıdır.
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Çok çekirdekli sunucularda tek process bazen CPU'yu tam kullanamaz. Prefork:

- Worker başına izole bellek (bir child crash'i diğerlerini etkilemez)
- Yüksek QPS'te throughput artışı sağlayabilir
- Ancak **paylaşımlı durum** (counter, cache) için SharedState gerekir (5.1.4)

Windows'ta davranış Linux'tan farklı olabilir — test etmeden prod'a alma.

---

## 3. Nasıl Yapılır?

### Fiber v3 prefork

```go
package main

import (
    "log"
    "os"

    "github.com/gofiber/fiber/v3"
)

func main() {
    app := fiber.New()
    app.Get("/pid", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"pid": os.Getpid()})
    })

    cfg := fiber.ListenConfig{
        EnablePrefork: true,
    }

    log.Fatal(app.Listen(":3000", cfg))
}
```

### Davranışı gözlemle

```bash
# 20 istek at — farklı PID'ler görmelisin
for i in $(seq 1 20); do curl -s localhost:3000/pid; echo; done
```

### Ne zaman aç/kapa

| Durum | Öneri |
|-------|-------|
| Dev / Windows | Genelde kapalı |
| Linux prod, CPU-bound | Denenebilir |
| In-memory global state | SharedState veya Redis şart |
| WebSocket sticky session | Reverse proxy ayarı gerekir |

### v2 → v3 farkı

```go
// v2 (ESKİ — kullanma)
// fiber.New(fiber.Config{Prefork: true})

// v3
app.Listen(":3000", fiber.ListenConfig{EnablePrefork: true})
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. `EnablePrefork: false` ile `/pid` endpoint'ine 10 istek at; tek PID gör.
2. `EnablePrefork: true` yap; birden fazla PID gör.
3. Global `var counter int` ile hit sayacı dene — prefork'ta tutarsızlık gözlemle.
4. Sonucu `notlarim/5.1.3-prefork.md` dosyasına yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Prefork + normal State ile global counter | SharedState veya harici store kullan |
| Windows'ta Linux beklentisi | OS farklarını dokümante et |
| v2 Prefork config kullanmak | v3'te ListenConfig.EnablePrefork |
| Prefork'u her projede default açmak | Profil al; her workload kazanmaz |

---

## 6. Mini Quiz

**S1:** Prefork v3'te nerede açılır?

**S2:** Her child process ne paylaşmaz?

**S3:** PID endpoint testi ne kanıtlar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `fiber.ListenConfig.EnablePrefork`
**C2:** Ayrı bellek alanı — normal app.State senkron değil
**C3:** Birden fazla worker process'in aktif olduğunu

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Prefork açık/kapalı iki modda `wrk` veya `hey` ile 30 saniyelik throughput karşılaştırması yap. CPU core sayısı ve RPS tablosu yaz.

---

## Sonraki Ders

→ [Ders 5.1.4 — SharedState ile prefork-safe durum](05-01-04-sharedstate-ile-prefork-safe-durum.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
